//! Each descriptor keeps only its last transition, excluding themes and links.
use super::{attributes::Addition, StyleBase};
use pyo3::{
    class::gc::{PyTraverseError, PyVisit},
    prelude::*,
    types::{PyList, PyTuple},
};

enum Action {
    Color(Py<PyAny>),
    Attribute(Addition),
    Background,
    Visible,
}

#[pyclass(frozen, module = "coloredstrings._native")]
pub struct Transition {
    action: Action,
    cache: Py<PyList>,
}

impl Transition {
    fn new(py: Python<'_>, action: Action) -> PyResult<Self> {
        Ok(Self {
            action,
            cache: PyList::new(py, [py.None()])?.unbind(),
        })
    }
}

#[pymethods]
impl Transition {
    #[staticmethod]
    fn color(py: Python<'_>, value: Py<PyAny>) -> PyResult<Self> {
        Self::new(py, Action::Color(value))
    }
    #[staticmethod]
    fn attribute(value: &Bound<'_, PyAny>) -> PyResult<Self> {
        let py = value.py();
        Self::new(py, Action::Attribute(Addition::new(value)?))
    }
    #[staticmethod]
    fn background(py: Python<'_>) -> PyResult<Self> {
        Self::new(py, Action::Background)
    }
    #[staticmethod]
    fn visible(py: Python<'_>) -> PyResult<Self> {
        Self::new(py, Action::Visible)
    }

    fn __traverse__(&self, visit: PyVisit<'_>) -> Result<(), PyTraverseError> {
        match &self.action {
            Action::Color(c) => visit.call(c)?,
            Action::Attribute(add) => add.visit(visit)?,
            _ => (),
        }
        visit.call(&self.cache)
    }

    fn __set__(&self, _obj: &Bound<'_, PyAny>, _value: &Bound<'_, PyAny>) -> PyResult<()> {
        Err(pyo3::exceptions::PyAttributeError::new_err(
            "style properties are read-only",
        ))
    }

    fn __get__<'py>(
        slf: &Bound<'py, Self>,
        obj: &Bound<'py, PyAny>,
        _owner: &Bound<'py, PyAny>,
    ) -> PyResult<Bound<'py, PyAny>> {
        if obj.is_none() {
            return Ok(slf.clone().into_any());
        }
        let py = obj.py();
        let cache = slf.get().cache.bind(py);
        let last = cache.get_item(0)?;
        if let Ok(pair) = last.cast_exact::<PyTuple>() {
            if pair.get_borrowed_item(0)?.is(obj) {
                return pair.get_item(1);
            }
        }
        let parent = obj.cast::<StyleBase>()?;
        let source = parent.get().state()?;
        let mut state = source.copy(py);
        match &slf.get().action {
            Action::Color(c) => state.color(c.clone_ref(py)),
            Action::Background => state.background(),
            Action::Visible => state.show(),
            Action::Attribute(add) => add.apply(py, &mut state.attrs)?,
        }
        let child = StyleBase::child(parent, state)?;
        if source.cacheable(py) {
            cache.set_item(0, (parent, &child))?;
        }
        Ok(child)
    }
}
