//! Compile each attribute set once. Keep its exact iteration order for
//! shared closing sequences and expose the same frozenset to Python.
use crate::color::{code, Ansi16Code};
use pyo3::{
    class::gc::{PyTraverseError, PyVisit},
    prelude::*,
    types::{PyFrozenSet, PyList, PyTuple},
};

#[pyclass(frozen)]
pub struct Attributes {
    mask: u64,
    pub members: Py<PyFrozenSet>,
    ordered: Box<[Ansi16Code]>,
}

#[pymethods]
impl Attributes {
    fn __traverse__(&self, visit: PyVisit<'_>) -> Result<(), PyTraverseError> {
        visit.call(&self.members)
    }
}

impl Attributes {
    pub fn from_set(set: &Bound<'_, PyFrozenSet>) -> PyResult<Option<Py<Self>>> {
        if set.is_empty() {
            return Ok(None);
        }
        let mut mask = 0;
        let mut ordered = Vec::with_capacity(set.len());
        for attr in set.iter() {
            let item = code(&attr)?;
            mask |= 1u64
                .checked_shl(item.start.into())
                .ok_or_else(|| pyo3::exceptions::PyValueError::new_err("unknown attribute"))?;
            if item.start != 0 {
                ordered.push(item);
            }
        }
        Py::new(
            set.py(),
            Self {
                mask,
                members: set.clone().unbind(),
                ordered: ordered.into_boxed_slice(),
            },
        )
        .map(Some)
    }

    pub fn apply(&self, frame: &mut coloredstrings_core::ansi::Frame) {
        frame.reset = self.mask & 1 != 0;
        for code in &self.ordered {
            frame.attribute(code.start, code.end);
        }
    }
}

pub struct Addition {
    single: Py<Attributes>,
    addition: Py<PyTuple>,
    // Cache one transition for fresh parents with the same attribute set.
    last: Py<PyList>,
}
impl Addition {
    pub fn new(value: &Bound<'_, PyAny>) -> PyResult<Self> {
        let py = value.py();
        Ok(Self {
            single: Attributes::from_set(&PyFrozenSet::new(py, [value])?)?.unwrap(),
            addition: PyTuple::new(py, [value])?.unbind(),
            last: PyList::new(py, [py.None()])?.unbind(),
        })
    }
    pub fn visit(&self, visit: PyVisit<'_>) -> Result<(), PyTraverseError> {
        visit.call(&self.single)?;
        visit.call(&self.addition)?;
        visit.call(&self.last)
    }
    pub fn apply(&self, py: Python<'_>, attrs: &mut Option<Py<Attributes>>) -> PyResult<()> {
        let Some(old) = attrs else {
            *attrs = Some(self.single.clone_ref(py));
            return Ok(());
        };
        let bit = self.single.get().mask;
        // Re-union can reorder larger sets, changing the byte order of shared resets.
        if old.get().mask == bit {
            return Ok(());
        }
        let cache = self.last.bind(py);
        let last = cache.get_item(0)?;
        if let Ok(entry) = last.cast_exact::<PyTuple>() {
            if entry.get_borrowed_item(0)?.is(old.bind(py)) {
                *old = entry.get_item(1)?.extract()?;
                return Ok(());
            }
        }
        let union = old
            .get()
            .members
            .bind(py)
            .call_method1(pyo3::intern!(py, "union"), (self.addition.bind(py),))?;
        let result = Attributes::from_set(union.cast()?)?.unwrap();
        cache.set_item(0, (old.bind(py), result.bind(py)))?;
        *old = result;
        Ok(())
    }
}
