//! Each eligible style retains at most one dynamic color. A cached child
//! cannot itself retain a child, even for arbitrarily long RGB chains.
use crate::{
    color::{Extended256, Rgb},
    StyleBase,
};
use pyo3::{
    exceptions::{PyTypeError, PyValueError},
    prelude::*,
    types::{PyInt, PyList, PyString, PyTuple},
};

pub type Cache = std::sync::OnceLock<Option<Py<PyList>>>;

pub enum Swatch<'py> {
    Rgb(Rgb),
    Palette(Extended256),
    Name(Bound<'py, PyString>),
}

impl<'py> Swatch<'py> {
    pub fn parse(
        color: &Bound<'py, PyAny>,
        g: Option<&Bound<'py, PyAny>>,
        b: Option<&Bound<'py, PyAny>>,
    ) -> PyResult<Self> {
        if color.is_instance_of::<PyInt>() {
            let (Some(g), Some(b)) = (g, b) else {
                return Err(PyValueError::new_err(
                    "You must specify 'green' and 'blue' components also",
                ));
            };
            return Ok(Self::Rgb(Rgb::new(color, g, b)?));
        }
        if let Ok(name) = color.cast::<PyString>() {
            return Ok(Self::Name(name.clone()));
        }
        if let Ok(tuple) = color.cast::<PyTuple>() {
            if tuple.len() != 3 {
                return Err(PyValueError::new_err(
                    "An RGB tuple must contain exactly three components",
                ));
            }
            return Ok(Self::Rgb(Rgb::new(
                &*tuple.get_borrowed_item(0)?,
                &*tuple.get_borrowed_item(1)?,
                &*tuple.get_borrowed_item(2)?,
            )?));
        }
        Err(PyTypeError::new_err(
            "Expected an RGB tuple, a color string, or three integers",
        ))
    }

    fn matches(&self, value: &Bound<'_, PyAny>) -> PyResult<bool> {
        Ok(match self {
            Self::Rgb(rgb) => value.cast::<Rgb>().is_ok_and(|v| v.get() == rgb),
            Self::Palette(index) => value.cast::<Extended256>().is_ok_and(|v| v.get() == index),
            Self::Name(name) => {
                name.is(value)
                    || (value.is_exact_instance_of::<PyString>()
                        && name.is_exact_instance_of::<PyString>()
                        && name.as_any().eq(value)?)
            }
        })
    }

    pub fn apply(self, parent: &Bound<'py, StyleBase>) -> PyResult<Bound<'py, PyAny>> {
        let py = parent.py();
        let base = parent.get();
        let cache = &base.swatch;
        if let Some(Some(entries)) = cache.get() {
            let entry = entries.bind(py).get_item(0)?;
            let pair = entry.cast_exact::<PyTuple>()?;
            if self.matches(&*pair.get_borrowed_item(0)?)? {
                return pair.get_item(1);
            }
        }
        let source = base.state()?;
        let (color, name) = match self {
            Self::Rgb(rgb) => (Bound::new(py, rgb)?.into_any(), None),
            Self::Palette(index) => (Bound::new(py, index)?.into_any(), None),
            Self::Name(name) => {
                let parsed = if name.is_exact_instance_of::<PyString>() {
                    name.to_str()
                        .ok()
                        .filter(|s| s.is_ascii())
                        .and_then(coloredstrings_core::palette::parse)
                } else {
                    None
                };
                let Some(channels) = parsed else {
                    // Preserve Python's Unicode case folding, custom str subclasses
                    // and the public error message for malformed colors.
                    let rgb = crate::color::rgb_from_hex_or_named_color(&name)?;
                    return StyleBase::_with_color(
                        parent,
                        Bound::new(py, rgb)?.into_any().unbind(),
                    );
                };
                let rgb = Bound::new(py, Rgb::from(channels))?.into_any();
                (rgb, Some(name.into_any()))
            }
        };
        let mut state = source.copy(py);
        state.color(color.clone().unbind());
        let child = StyleBase::child(parent, state)?;
        if !matches!(cache.get(), Some(None)) && source.cacheable(py) {
            let pair = (name.as_ref().unwrap_or(&color), &child);
            let _ = child.cast::<StyleBase>()?.get().swatch.set(None);
            if let Some(Some(entries)) = cache.get() {
                entries.bind(py).set_item(0, pair)?;
            } else {
                let _ = cache.set(Some(PyList::new(py, [pair])?.unbind()));
            }
        }
        Ok(child)
    }
}
