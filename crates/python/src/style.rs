//! Immutable style state. Derived styles share unchanged objects and never
//! inherit a parent's compiled render cache.
use super::{attributes::Attributes, StyleBase};
use pyo3::{
    class::gc::{PyTraverseError, PyVisit},
    prelude::*,
    types::{PyDict, PyFrozenSet, PyMappingProxy, PyString, PyTuple},
};

pub struct State {
    fg: Py<PyAny>,
    bg: Py<PyAny>,
    pub attrs: Option<Py<Attributes>>,
    next_bg: bool,
    mode: Py<PyAny>,
    visible: bool,
    extensions: Py<PyDict>,
    url: Py<PyAny>,
}

impl State {
    pub fn copy(&self, py: Python<'_>) -> Self {
        Self {
            fg: self.fg.clone_ref(py),
            bg: self.bg.clone_ref(py),
            attrs: self.attrs.as_ref().map(|a| a.clone_ref(py)),
            next_bg: self.next_bg,
            mode: self.mode.clone_ref(py),
            visible: self.visible,
            extensions: self.extensions.clone_ref(py),
            url: self.url.clone_ref(py),
        }
    }
    pub fn visible_only(&self) -> bool {
        self.visible
    }
    pub fn cacheable(&self, py: Python<'_>) -> bool {
        self.url.is_none(py) && self.extensions.bind(py).is_empty()
    }
    pub fn color(&mut self, value: Py<PyAny>) {
        if self.next_bg {
            self.bg = value;
        } else {
            self.fg = value;
        }
        self.next_bg = false;
    }
    pub fn background(&mut self) {
        self.next_bg = true;
    }
    pub fn show(&mut self) {
        self.visible = true;
    }
}

impl StyleBase {
    pub fn state(&self) -> PyResult<&State> {
        self.state
            .get()
            .ok_or_else(|| pyo3::exceptions::PyRuntimeError::new_err("uninitialized style"))
    }
    pub fn child<'py>(parent: &Bound<'py, Self>, state: State) -> PyResult<Bound<'py, PyAny>> {
        let child = Self::allocate(parent)?;
        child.cast::<Self>()?.get().install(state)?;
        Ok(child)
    }
    fn install(&self, state: State) -> PyResult<()> {
        self.state
            .set(state)
            .map_err(|_| pyo3::exceptions::PyTypeError::new_err("style is immutable"))
    }
}
#[pymethods]
impl StyleBase {
    #[new]
    #[pyo3(signature = (*_args, **_kwargs))]
    fn new(_args: &Bound<'_, PyTuple>, _kwargs: Option<&Bound<'_, PyDict>>) -> Self {
        Self::empty()
    }

    #[allow(clippy::too_many_arguments)]
    fn _initialize(
        &self,
        fg: Py<PyAny>,
        bg: Py<PyAny>,
        attrs: &Bound<'_, PyFrozenSet>,
        next_bg: bool,
        mode: Py<PyAny>,
        visible: bool,
        extensions: Option<&Bound<'_, PyDict>>,
        url: Py<PyAny>,
    ) -> PyResult<()> {
        self.install(State {
            fg,
            bg,
            attrs: Attributes::from_set(attrs)?,
            next_bg,
            mode,
            visible,
            extensions: match extensions {
                Some(entries) => entries.copy()?,
                None => PyDict::new(attrs.py()),
            }
            .unbind(),
            url,
        })
    }
    fn __traverse__(&self, visit: PyVisit<'_>) -> Result<(), PyTraverseError> {
        if let Some(Some(entries)) = self.swatch.get() {
            visit.call(entries)?;
        }
        if let Some(s) = self.state.get() {
            visit.call(&s.fg)?;
            visit.call(&s.bg)?;
            if let Some(attrs) = &s.attrs {
                visit.call(attrs)?;
            }
            visit.call(&s.mode)?;
            visit.call(&s.extensions)?;
            visit.call(&s.url)?;
        }
        Ok(())
    }
    #[getter]
    fn fg(&self) -> PyResult<&Py<PyAny>> {
        Ok(&self.state()?.fg)
    }
    #[getter]
    fn bg(&self) -> PyResult<&Py<PyAny>> {
        Ok(&self.state()?.bg)
    }
    #[getter]
    fn attrs<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyFrozenSet>> {
        match &self.state()?.attrs {
            None => PyFrozenSet::empty(py),
            Some(attrs) => Ok(attrs.get().members.bind(py).clone()),
        }
    }
    #[getter]
    pub fn mode(&self) -> PyResult<&Py<PyAny>> {
        Ok(&self.state()?.mode)
    }
    #[getter]
    fn extensions<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyMappingProxy>> {
        Ok(PyMappingProxy::new(
            py,
            self.state()?.extensions.bind(py).as_mapping(),
        ))
    }
    #[getter]
    pub fn url(&self) -> PyResult<&Py<PyAny>> {
        Ok(&self.state()?.url)
    }
    #[getter]
    fn only_visible_if_colors_enabled(&self) -> PyResult<bool> {
        Ok(self.state()?.visible)
    }
    #[getter]
    fn next_color_for_bg(&self) -> PyResult<bool> {
        Ok(self.state()?.next_bg)
    }
    #[pyo3(signature=(color,g=None,b=None))]
    fn rgb<'py>(
        slf: &Bound<'py, Self>,
        color: &Bound<'py, PyAny>,
        g: Option<&Bound<'py, PyAny>>,
        b: Option<&Bound<'py, PyAny>>,
    ) -> PyResult<Bound<'py, PyAny>> {
        crate::swatch::Swatch::parse(color, g, b)?.apply(slf)
    }
    fn color256<'py>(
        slf: &Bound<'py, Self>,
        index: &Bound<'py, PyAny>,
    ) -> PyResult<Bound<'py, PyAny>> {
        crate::swatch::Swatch::Palette(crate::color::Extended256::new(index)?).apply(slf)
    }
    pub fn _with_color<'py>(
        slf: &Bound<'py, Self>,
        value: Py<PyAny>,
    ) -> PyResult<Bound<'py, PyAny>> {
        let mut state = slf.get().state()?.copy(slf.py());
        state.color(value);
        Self::child(slf, state)
    }
    #[pyo3(signature=(**changes))]
    fn _replace<'py>(
        slf: &Bound<'py, Self>,
        changes: Option<&Bound<'py, PyDict>>,
    ) -> PyResult<Bound<'py, PyAny>> {
        let mut state = slf.get().state()?.copy(slf.py());
        if let Some(entries) = changes {
            for (key, value) in entries.iter() {
                match key.cast::<PyString>()?.to_str()? {
                    "fg" => state.fg = value.unbind(),
                    "bg" => state.bg = value.unbind(),
                    "attrs" => state.attrs = Attributes::from_set(value.cast()?)?,
                    "mode" => state.mode = value.unbind(),
                    "url" => state.url = value.unbind(),
                    "extensions" => state.extensions = value.cast::<PyDict>()?.copy()?.unbind(),
                    "next_color_for_bg" => state.next_bg = value.extract()?,
                    "only_visible_if_colors_enabled" => state.visible = value.extract()?,
                    _ => {
                        return Err(pyo3::exceptions::PyTypeError::new_err(
                            "unknown style field",
                        ))
                    }
                }
            }
        }
        Self::child(slf, state)
    }

    #[pyo3(signature=(text,mode=None))]
    fn _render_text<'py>(
        slf: &Bound<'py, Self>,
        text: &Bound<'py, PyString>,
        mode: Option<u8>,
    ) -> PyResult<Bound<'py, PyAny>> {
        let Some(depth) = mode else {
            return Self::render_one(slf, text);
        };
        let base = slf.get();
        if depth == 0 {
            return Ok(if base.state()?.visible {
                pyo3::intern!(slf.py(), "").clone().into_any()
            } else {
                text.clone().into_any()
            });
        }
        // Only allocate the other depths if a call overrides this style's mode.
        let slots = base.overrides.get_or_init(Box::default);
        let Some(slot) = slots.get(usize::from(depth - 1)) else {
            return Err(pyo3::exceptions::PyValueError::new_err(
                "invalid color mode",
            ));
        };
        let codes = match slot.get() {
            Some(value) => value,
            None => {
                let compiled = super::Codes::load(slf, depth)?;
                slot.get_or_init(|| Box::new(compiled))
            }
        };
        if let Some(plain) = &codes.plain {
            if text.is_exact_instance_of::<PyString>() {
                if let Some(out) = plain.render(text)? {
                    return Ok(out);
                }
            }
        }
        codes.render(base.state()?.visible, text)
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
                return Self::render_one(slf, &value);
            }
        }
        slf.call_method("_render_args", args, kwargs)
    }
}

impl State {
    pub fn compile(&self, py: Python<'_>, depth: u8) -> PyResult<coloredstrings_core::ansi::Frame> {
        let mut frame = coloredstrings_core::ansi::Frame::new();
        if !self.fg.is_none(py) {
            frame.color(super::color::read(self.fg.bind(py))?, false, depth);
        }
        if !self.bg.is_none(py) {
            frame.color(super::color::read(self.bg.bind(py))?, true, depth);
        }
        if let Some(attrs) = &self.attrs {
            attrs.get().apply(&mut frame);
        }
        Ok(frame)
    }
}
