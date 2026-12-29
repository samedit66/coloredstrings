//! Reusable yachalk-style chains. Preserve insertion order for nested resets.
use crate::{contains, join, unicode, Restore};
use coloredstrings_core::{
    ansi::{push_sgr, Color, Frame},
    color::hex_rgb,
    multiline_bytes,
};
use pyo3::{
    exceptions::{PyAttributeError, PyValueError},
    prelude::*,
    types::{PyString, PyTuple},
};

#[derive(Clone, PartialEq)]
enum Op {
    Visible,
    Custom(String, String),
    Pair(u8, u8),
    Rgb(u8, u8, u8, bool),
}

impl Op {
    fn parse(name: &str) -> Option<Self> {
        let pair = match name {
            "visible" => return Some(Self::Visible),
            "reset" => (0, 0),
            "bold" => (1, 22),
            "dim" => (2, 22),
            "italic" => (3, 23),
            "underline" => (4, 24),
            "inverse" => (7, 27),
            "hidden" => (8, 28),
            "strikethrough" => (9, 29),
            "overline" => (53, 55),
            _ => {
                let bg = name.starts_with("bg_");
                let color = name.strip_prefix("bg_").unwrap_or(name);
                let code = match color {
                    "grey" | "gray" => 90,
                    _ => {
                        let basic = color.strip_suffix("_bright").unwrap_or(color);
                        let code = super::named(basic).filter(|n| *n < 90)?;
                        code + if basic == color { 0 } else { 60 }
                    }
                };
                if bg {
                    (code + 10, 49)
                } else {
                    (code, 39)
                }
            }
        };
        Some(Self::Pair(pair.0, pair.1))
    }
    fn hex(value: &str, bg: bool) -> PyResult<Self> {
        let (r, g, b) = hex_rgb(value)
            .filter(|_| !value.starts_with("0x"))
            .ok_or_else(|| PyValueError::new_err("invalid hex color"))?;
        Ok(Self::Rgb(r, g, b, bg))
    }
}

#[pyclass(frozen, dict, module = "coloredstrings._native")]
pub struct Chalk {
    ops: Vec<Op>,
    boundaries: Vec<(usize, usize)>,
    depth: u8,
    visible: bool,
    start: Py<PyString>,
    end: Py<PyString>,
}

impl Chalk {
    fn compile(py: Python<'_>, ops: Vec<Op>, depth: u8) -> Self {
        let mut start = String::new();
        let mut end = String::new();
        let mut visible = false;
        let mut boundaries = Vec::with_capacity(ops.len());
        for op in &ops {
            match *op {
                Op::Visible => {
                    visible = true;
                    continue;
                }
                Op::Custom(ref open, ref close) => {
                    start.push_str(open);
                    end.push_str(close);
                }
                Op::Pair(open, close) => {
                    push_sgr(&mut start, open);
                    push_sgr(&mut end, close);
                }
                Op::Rgb(r, g, b, bg) => {
                    let mut frame = Frame::new();
                    frame.color(Color::Rgb(r, g, b), bg, depth);
                    start.push_str(&frame.start);
                    end.push_str(&frame.end);
                }
            }
            boundaries.push((start.len(), end.len()));
        }
        Self {
            boundaries,
            depth,
            ops,
            visible,
            start: PyString::new(py, &start).unbind(),
            end: PyString::new(py, &end).unbind(),
        }
    }

    fn append(slf: &Bound<'_, Self>, op: Op) -> PyResult<Py<Self>> {
        let current = slf.get();
        let mut ops = Vec::with_capacity(current.ops.len() + 1);
        ops.extend_from_slice(&current.ops);
        ops.push(op);
        Py::new(slf.py(), Self::compile(slf.py(), ops, current.depth))
    }

    fn render<'py>(&self, mut text: Bound<'py, PyString>) -> PyResult<Bound<'py, PyAny>> {
        let py = text.py();
        if self.depth == 0 {
            return Ok(if self.visible {
                PyString::new(py, "")
            } else {
                text
            }
            .into_any());
        }
        let start = self.start.bind(py);
        let end = self.end.bind(py);
        // Even an empty inner style can trigger the outer style's restore rules.
        if start.is_empty()? && end.is_empty()? {
            return Ok(text.into_any());
        }
        if contains(&text, 27)? {
            let (mut opens, mut closes) = (0, 0);
            for &(i, j) in &self.boundaries {
                let open = &start.to_str()?[opens..i];
                let close = &end.to_str()?[closes..j];
                (opens, closes) = (i, j);
                text = Restore::new(&PyString::new(py, close), &PyString::new(py, open))?
                    .apply(&text)?;
            }
            let bytes = unicode::encode(&text)?;
            if let Some(result) = reset_spans(
                bytes.as_bytes(),
                start.to_str()?.as_bytes(),
                end.to_str()?.as_bytes(),
            ) {
                text = unicode::decode(py, &result)?;
            }
        }
        if !contains(&text, b'\n')? {
            return join::join([start, &text, end]);
        }
        let encoded = unicode::encode(&text)?;
        let prefix = start.to_str()?.as_bytes();
        let result = multiline_bytes(encoded.as_bytes(), prefix, prefix, end.to_str()?.as_bytes());
        Ok(unicode::decode(py, &result)?.into_any())
    }
}

// Pair successive resets within a line, including any intervening text.
fn reset_spans(text: &[u8], start: &[u8], end: &[u8]) -> Option<Vec<u8>> {
    let reset = super::RESET.as_bytes();
    let mut next = 0;
    let mut first = None;
    let mut out = Vec::new();
    for (i, w) in text.windows(reset.len()).enumerate() {
        if w[0] == b'\n' {
            first = None;
        }
        if w != reset {
            continue;
        }
        if let Some(left) = first.take() {
            out.extend_from_slice(&text[next..left]);
            out.extend_from_slice(end);
            next = i + reset.len();
            out.extend_from_slice(&text[left..next]);
            out.extend_from_slice(start);
        } else {
            first = Some(i);
        }
    }
    if next == 0 {
        return None;
    }
    out.extend_from_slice(&text[next..]);
    Some(out)
}

#[pymethods]
impl Chalk {
    #[new]
    fn new(py: Python<'_>, depth: u8) -> Self {
        Self::compile(py, Vec::new(), depth)
    }
    fn __getattr__(slf: &Bound<'_, Self>, name: &str) -> PyResult<Py<Self>> {
        let op = Op::parse(name).ok_or_else(|| PyAttributeError::new_err(name.to_owned()))?;
        let current = slf.get();
        // A reset can delimit nested spans. Repeating other named styles is idempotent.
        if op != Op::Pair(0, 0) && current.ops.last() == Some(&op) {
            return Ok(slf.clone().unbind());
        }
        let child = Self::append(slf, op)?;
        // Cache only short, named chains. Dynamic colors are never stored on a parent.
        if (1..=2).contains(&current.ops.len()) {
            slf.setattr(name, &child)?;
        }
        Ok(child)
    }
    fn style(slf: &Bound<'_, Self>, code: &Bound<'_, PyTuple>) -> PyResult<Py<Self>> {
        let op = if let Ok((on, off)) = code.extract::<(u8, u8)>() {
            Op::Pair(on, off)
        } else {
            let (on, off) = code.extract::<(String, String)>()?;
            Op::Custom(on, off)
        };
        Self::append(slf, op)
    }
    fn rgb(slf: &Bound<'_, Self>, r: u8, g: u8, b: u8) -> PyResult<Py<Self>> {
        Self::append(slf, Op::Rgb(r, g, b, false))
    }
    fn bg_rgb(slf: &Bound<'_, Self>, r: u8, g: u8, b: u8) -> PyResult<Py<Self>> {
        Self::append(slf, Op::Rgb(r, g, b, true))
    }
    fn hex(slf: &Bound<'_, Self>, hex: &str) -> PyResult<Py<Self>> {
        Self::append(slf, Op::hex(hex, false)?)
    }
    fn bg_hex(slf: &Bound<'_, Self>, hex: &str) -> PyResult<Py<Self>> {
        Self::append(slf, Op::hex(hex, true)?)
    }

    #[pyo3(signature=(*args,sep=" ",mode=None))]
    fn __call__<'py>(
        &self,
        args: &Bound<'py, PyTuple>,
        sep: &str,
        mode: Option<u8>,
    ) -> PyResult<Bound<'py, PyAny>> {
        let py = args.py();
        let text = if args.len() == 1 {
            args.get_item(0)?.str()?
        } else {
            let values = args
                .iter()
                .map(|arg| arg.str())
                .collect::<PyResult<Vec<_>>>()?;
            PyString::new(py, sep)
                .call_method1("join", (values,))?
                .cast_into()?
        };
        if let Some(depth) = mode.filter(|d| *d != self.depth) {
            return Self::compile(py, self.ops.clone(), depth).render(text);
        }
        self.render(text)
    }
}
