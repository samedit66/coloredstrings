use pyo3::{
    prelude::*,
    types::{PyList, PyTuple},
};

use pyo3::class::gc::{PyTraverseError, PyVisit};

// Share the Python getter's one-entry cache. Class access returns the
// original property and misses keep Python's validation and eviction rules.
#[pyclass(frozen, module = "coloredstrings._native")]
pub struct Transition {
    prop: Py<PyAny>,
    cache: Py<PyList>,
    getter: Py<PyAny>,
}

#[pymethods]
impl Transition {
    #[new]
    fn new(py: Python, prop: Py<PyAny>, cache: Py<PyList>) -> PyResult<Self> {
        let getter = prop.getattr(py, "fget")?;
        Ok(Self {
            prop,
            cache,
            getter,
        })
    }
    fn __traverse__(&self, visit: PyVisit<'_>) -> Result<(), PyTraverseError> {
        visit.call(&self.prop)?;
        visit.call(&self.getter)?;
        visit.call(&self.cache)
    }

    fn __set__(&self, obj: &Bound<'_, PyAny>, value: &Bound<'_, PyAny>) -> PyResult<()> {
        self.prop
            .bind(obj.py())
            .call_method1("__set__", (obj, value))?;
        Ok(())
    }

    fn __get__<'py>(
        &self,
        obj: &Bound<'py, PyAny>,
        _owner: &Bound<'py, PyAny>,
    ) -> PyResult<Bound<'py, PyAny>> {
        let py = obj.py();
        if obj.is_none() {
            return Ok(self.prop.bind(py).clone());
        }
        let cache = self.cache.bind(py);
        let last = cache.get_item(0)?;
        if let Ok(pair) = last.cast_exact::<PyTuple>() {
            if pair.get_borrowed_item(0)?.is(obj) {
                return pair.get_item(1);
            }
        }
        self.getter.bind(py).call1((obj,))
    }
}
