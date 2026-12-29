mod attributes;
mod color;
mod join;
mod nested;
mod palette;
mod plain;
mod strip;
mod style;
mod swatch;
mod transition;
mod vector;
use pyo3::ffi;
use pyo3::prelude::*;
use pyo3::types::{PyString, PyTuple};
use std::sync::OnceLock;

struct Restore {
    close: Py<PyString>,
    reopen: Py<PyString>,
}

impl Restore {
    fn new(close: &Bound<'_, PyString>, start: &Bound<'_, PyString>) -> PyResult<Self> {
        Ok(Self {
            close: close.clone().unbind(),
            reopen: close.add(start)?.extract()?,
        })
    }

    fn apply<'py>(&self, text: &Bound<'py, PyString>) -> PyResult<Bound<'py, PyString>> {
        // SAFETY: all three strings stay alive and PyUnicode_Replace returns
        // a new reference to a string, or null with an exception set.
        let result = unsafe {
            Bound::from_owned_ptr_or_err(
                text.py(),
                ffi::PyUnicode_Replace(
                    text.as_ptr(),
                    self.close.as_ptr(),
                    self.reopen.as_ptr(),
                    -1,
                ),
            )
        }?;
        Ok(result.cast_into()?)
    }
}

struct Codes {
    plain: Option<plain::Plain>,
    prefix: Py<PyString>,
    start: Py<PyString>,
    end: Py<PyString>,
    nested: OnceLock<Option<Box<nested::Rules>>>,
    link_offset: Option<usize>,
    reset: bool,
    restores: OnceLock<Vec<Restore>>,
}

impl Codes {
    fn load(style: &Bound<'_, StyleBase>, depth: u8) -> PyResult<Option<Self>> {
        let py = style.py();
        let state = style.get().state()?;
        let Some(mut frame) = state.compile(py, depth)? else {
            return Ok(None);
        };
        let url = style.get().url()?.bind(py);
        let mut start = PyString::new(py, &frame.start);
        let mut link_offset = None;
        if !url.is_none() {
            link_offset = Some(frame.start.len());
            frame.end.insert_str(0, "\x1b]8;;\x1b\\");
            // Concatenate as Python strings to preserve isolated surrogates.
            start = start
                .add(pyo3::intern!(py, "\x1b]8;;"))?
                .add(url.str()?)?
                .add(pyo3::intern!(py, "\x1b\\"))?
                .cast_into()?;
        }
        let prefix = if frame.reset {
            pyo3::intern!(py, "\x1b[0m").add(&start)?.cast_into()?
        } else {
            start.clone()
        };
        let end = PyString::new(py, &frame.end);
        Ok(Some(Self {
            plain: plain::Plain::new(&prefix, &end),
            prefix: prefix.unbind(),
            start: start.unbind(),
            end: end.unbind(),
            reset: frame.reset,
            link_offset,
            nested: OnceLock::new(),
            restores: OnceLock::new(),
        }))
    }

    // A link may contain arbitrary text or lone surrogates. Only decode the SGR part.
    fn sgr_start<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyString>> {
        let start = self.start.bind(py);
        if let Some(offset) = self.link_offset {
            return Ok(start
                .get_item(pyo3::types::PySlice::new(py, 0, offset as isize, 1))?
                .cast_into()?);
        }
        Ok(start.clone())
    }

    fn pairs<'a>(
        &'a self,
        py: Python<'a>,
        start: &'a str,
    ) -> PyResult<impl Iterator<Item = (&'a str, &'a str)>> {
        let end = self
            .end
            .bind(py)
            .to_str()?
            .trim_start_matches("\x1b]8;;\x1b\\");
        Ok(start
            .split_inclusive('m')
            .zip(end.split_inclusive('m').rev()))
    }

    fn restore<'py>(&self, text: &Bound<'py, PyString>) -> PyResult<Bound<'py, PyString>> {
        let rules = match self.restores.get() {
            Some(rules) => rules,
            None => {
                let mut rules = Vec::new();
                // Apply in the same order as Python: bold and dim share a close code.
                let py = text.py();
                let start = self.sgr_start(py)?;
                for (start, end) in self.pairs(py, start.to_str()?)? {
                    rules.push(Restore::new(
                        &PyString::new(py, end),
                        &PyString::new(py, start),
                    )?);
                }
                if let Some(offset) = self.link_offset {
                    let link = self.start.bind(py).get_item(pyo3::types::PySlice::new(
                        py,
                        offset as isize,
                        isize::MAX,
                        1,
                    ))?;
                    rules.push(Restore::new(
                        pyo3::intern!(py, "\x1b]8;;\x1b\\"),
                        link.cast()?,
                    )?);
                }
                rules.push(Restore::new(
                    pyo3::intern!(py, "\x1b[0m"),
                    self.start.bind(py),
                )?);
                self.restores.get_or_init(|| rules)
            }
        };
        rules
            .iter()
            .try_fold(text.clone(), |value, rule| rule.apply(&value))
    }

    fn render<'py>(
        &self,
        style: &Bound<'py, StyleBase>,
        text: &Bound<'py, PyString>,
    ) -> PyResult<Option<Bound<'py, PyAny>>> {
        let py = text.py();
        if text.code_point_len()? == 0 {
            if !self.reset || style.get().state()?.visible_only() {
                return Ok(Some(text.clone().into_any()));
            }
            return join::join([self.prefix.bind(py), text, self.end.bind(py)]).map(Some);
        }
        let restored;
        let text = if contains(text, 27)? {
            let rules = match self.nested.get() {
                Some(rules) => rules,
                None => {
                    let loaded = nested::Rules::compile(self, py)?.map(Box::new);
                    self.nested.get_or_init(|| loaded)
                }
            };
            if let Some(result) = rules.as_ref().and_then(|r| r.render(self, text)) {
                return Ok(Some(result.into_any()));
            }
            restored = self.restore(text)?;
            &restored
        } else {
            text
        };
        let prefix = self.prefix.bind(py);
        let end = self.end.bind(py);
        if !contains(text, b'\n')? {
            return join::join([prefix, text, end]).map(Some);
        }

        // Python strings can contain unpaired surrogates. Delegate those to Python.
        let (Ok(text), Ok(prefix), Ok(start), Ok(end)) = (
            text.to_str(),
            prefix.to_str(),
            self.start.bind(py).to_str(),
            end.to_str(),
        ) else {
            return Ok(None);
        };
        let out = coloredstrings_core::Style::new(prefix, end).multiline(text, start);
        Ok(Some(PyString::new(py, &out).into_any()))
    }
}

#[inline]
fn contains(text: &Bound<'_, PyString>, c: u8) -> PyResult<bool> {
    // PyUnicode_FindChar clamps the end index to the string length.
    let size = isize::MAX;
    // SAFETY: text is a live Python string, searched over its full length.
    match unsafe { ffi::PyUnicode_FindChar(text.as_ptr(), c.into(), 0, size, 1) } {
        -2 => Err(PyErr::fetch(text.py())),
        -1 => Ok(false),
        _ => Ok(true),
    }
}

#[pyclass(subclass, frozen, module = "coloredstrings._native")]
struct StyleBase {
    state: OnceLock<style::State>,
    swatch: swatch::Cache,
    vector: ffi::vectorcallfunc,
    codes: OnceLock<Option<Codes>>,
    overrides: OnceLock<Box<[OnceLock<Box<Codes>>; 3]>>,
}

impl StyleBase {
    fn empty() -> Self {
        Self {
            vector: vector::call,
            state: OnceLock::new(),
            swatch: OnceLock::new(),
            codes: OnceLock::new(),
            overrides: OnceLock::new(),
        }
    }
    fn render_one<'py>(
        slf: &Bound<'py, Self>,
        value: &Bound<'py, PyString>,
    ) -> PyResult<Option<Bound<'py, PyAny>>> {
        let cache = &slf.get().codes;
        // Load outside the lock because attribute access can run Python.
        let codes = match cache.get() {
            Some(codes) => codes,
            None => {
                let loaded = Codes::load(slf, slf.get().mode()?.extract(slf.py())?)?;
                cache.get_or_init(|| loaded)
            }
        };
        match codes {
            Some(codes) => codes.render(slf, value),
            None if slf.get().state()?.visible_only() => {
                Ok(Some(pyo3::intern!(slf.py(), "").clone().into_any()))
            }
            None => Ok(Some(value.clone().into_any())),
        }
    }
}

impl StyleBase {
    fn allocate<'py>(slf: &Bound<'py, Self>) -> PyResult<Bound<'py, PyAny>> {
        let py = slf.py();
        // Invoke the native constructor with the concrete subtype, just as
        // StyleBase.__new__(type(self)) would, without a Python method lookup.
        let base = py.get_type::<StyleBase>();
        let child = unsafe {
            let slot = ffi::PyType_GetSlot(base.as_type_ptr(), ffi::Py_tp_new);
            if slot.is_null() {
                return Err(pyo3::exceptions::PyTypeError::new_err(
                    "missing native constructor",
                ));
            }
            let new = std::mem::transmute::<*mut std::ffi::c_void, ffi::newfunc>(slot);
            Bound::from_owned_ptr_or_err(
                py,
                new(
                    slf.get_type().as_type_ptr(),
                    PyTuple::empty(py).as_ptr(),
                    std::ptr::null_mut(),
                ),
            )?
        };
        Ok(child)
    }
}

#[pymodule]
fn _native(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(strip::strip_ansi, m)?)?;
    m.add_function(wrap_pyfunction!(color::palette, m)?)?;
    m.add_function(wrap_pyfunction!(color::ansi16, m)?)?;
    m.add_function(wrap_pyfunction!(color::hex_rgb, m)?)?;
    m.add_function(wrap_pyfunction!(palette::named_colors, m)?)?;
    m.add_class::<color::Rgb>()?;
    m.add_class::<color::Extended256>()?;
    m.add_class::<color::Ansi16Code>()?;
    m.add_class::<transition::Transition>()?;
    m.add_function(wrap_pyfunction!(vector::builder_type, m)?)?;
    m.add_class::<StyleBase>()
}
