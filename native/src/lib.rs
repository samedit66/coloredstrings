mod join;
mod nested;
mod plain;
mod transition;
mod vector;
use pyo3::ffi;
use pyo3::prelude::*;
use pyo3::types::{PyDict, PyString, PyTuple};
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
    nested: OnceLock<Option<nested::Rules>>,
    restores: OnceLock<Vec<Restore>>,
}

impl Codes {
    fn load(style: &Bound<'_, StyleBase>) -> PyResult<Option<Self>> {
        let codes = style.getattr("_codes")?;
        if codes.is_none() {
            return Ok(None);
        }
        let prefix: Py<PyString> = codes.getattr("prefix")?.extract()?;
        let end: Py<PyString> = codes.getattr("end")?.extract()?;
        Ok(Some(Self {
            plain: plain::Plain::new(prefix.bind(style.py()), end.bind(style.py())),
            prefix,
            start: codes.getattr("start")?.extract()?,
            end,
            nested: OnceLock::new(),
            restores: OnceLock::new(),
        }))
    }

    fn restore<'py>(
        &self,
        style: &Bound<'py, StyleBase>,
        text: &Bound<'py, PyString>,
    ) -> PyResult<Bound<'py, PyString>> {
        let rules = match self.restores.get() {
            Some(rules) => rules,
            None => {
                let mut rules = Vec::new();
                // Apply in the same order as Python: bold and dim share a close code.
                for pair in style.getattr("_codes")?.getattr("pairs")?.try_iter()? {
                    let pair = pair?;
                    rules.push(Restore::new(
                        pair.getattr("end")?.cast()?,
                        pair.getattr("start")?.cast()?,
                    )?);
                }
                let py = text.py();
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
            return Ok(None);
        }
        let restored;
        let text = if contains(text, 27)? {
            let rules = match self.nested.get() {
                Some(rules) => rules,
                None => {
                    let loaded = nested::Rules::compile(style)?;
                    self.nested.get_or_init(|| loaded)
                }
            };
            if let Some(result) = rules.as_ref().and_then(|r| r.render(self, text)) {
                return Ok(Some(result.into_any()));
            }
            restored = self.restore(style, text)?;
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
        let mut out = String::with_capacity(prefix.len() + text.len() + end.len());
        out.push_str(prefix);
        let mut rest = text;
        while let Some((line, tail)) = rest.split_once('\n') {
            let body = line.strip_suffix('\r').unwrap_or(line);
            out.push_str(body);
            out.push_str(end);
            out.push_str(&line[body.len()..]);
            out.push('\n');
            out.push_str(start);
            rest = tail;
        }
        out.push_str(rest);
        out.push_str(end);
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
    vector: ffi::vectorcallfunc,
    codes: OnceLock<Option<Codes>>,
}

impl StyleBase {
    fn empty() -> Self {
        Self {
            vector: vector::call,
            codes: OnceLock::new(),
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
                let loaded = Codes::load(slf)?;
                cache.get_or_init(|| loaded)
            }
        };
        match codes {
            Some(codes) => codes.render(slf, value),
            None => Ok(None),
        }
    }
}

#[pymethods]
impl StyleBase {
    #[new]
    #[pyo3(signature = (*_args, **_kwargs))]
    fn new(_args: &Bound<'_, PyTuple>, _kwargs: Option<&Bound<'_, PyDict>>) -> Self {
        Self::empty()
    }

    // Only the concrete builder uses this path. Python subclasses keep
    // dataclasses.replace so that their fields and initialization are preserved.
    fn _derive_native<'py>(
        slf: &Bound<'py, Self>,
        fg: &Bound<'py, PyAny>,
        bg: &Bound<'py, PyAny>,
        attrs: &Bound<'py, PyAny>,
        next_bg: &Bound<'py, PyAny>,
    ) -> PyResult<Bound<'py, PyAny>> {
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
        let fields = child.getattr(pyo3::intern!(py, "__dict__"))?;
        let fields = fields.cast::<PyDict>()?;
        fields.set_item(pyo3::intern!(py, "fg"), fg)?;
        fields.set_item(pyo3::intern!(py, "bg"), bg)?;
        fields.set_item(pyo3::intern!(py, "attrs"), attrs)?;
        fields.set_item(pyo3::intern!(py, "next_color_for_bg"), next_bg)?;
        for name in [
            pyo3::intern!(py, "mode"),
            pyo3::intern!(py, "only_visible_if_colors_enabled"),
            pyo3::intern!(py, "extensions"),
            pyo3::intern!(py, "url"),
        ] {
            fields.set_item(name, slf.getattr(name)?)?;
        }
        Ok(child)
    }

    fn __getnewargs__<'py>(&self, py: Python<'py>) -> Bound<'py, PyTuple> {
        PyTuple::empty(py)
    }

    #[pyo3(signature = (*args, **kwargs))]
    fn __call__<'py>(
        slf: &Bound<'py, Self>,
        args: &Bound<'py, PyTuple>,
        kwargs: Option<&Bound<'py, PyDict>>,
    ) -> PyResult<Bound<'py, PyAny>> {
        if kwargs.is_none() && args.len() == 1 {
            let arg = args.get_borrowed_item(0)?;
            if let Ok(value) = arg.cast_exact::<PyString>() {
                if let Some(result) = Self::render_one(slf, &value)? {
                    return Ok(result);
                }
            }
        }
        slf.call_method("_call_python", args, kwargs)
    }
}

#[pymodule]
fn _native(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<transition::Transition>()?;
    m.add_function(wrap_pyfunction!(vector::builder_type, m)?)?;
    m.add_class::<StyleBase>()
}
