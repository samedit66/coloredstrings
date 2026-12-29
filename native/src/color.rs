use coloredstrings_core::color;
use pyo3::prelude::*;

#[pyfunction]
pub fn palette(r: u8, g: u8, b: u8) -> u8 {
    color::palette(r, g, b)
}
#[pyfunction]
pub fn ansi16(code: i64, eps: f64) -> i64 {
    color::ansi16(code, eps)
}
#[pyfunction]
pub fn hex_rgb(text: &str) -> Option<(u8, u8, u8)> {
    color::hex_rgb(text)
}

use pyo3::{
    exceptions::{PyTypeError, PyValueError},
    types::{PyBool, PyInt},
};

fn channel(value: &Bound<'_, PyAny>, name: &str) -> PyResult<u8> {
    if value.is_instance_of::<PyBool>() || !value.is_instance_of::<PyInt>() {
        return Err(PyTypeError::new_err(format!("{name} must be an integer")));
    }
    value.extract::<u8>().map_err(|_| {
        PyValueError::new_err(format!("{name} must be between 0 and 255, got {value}"))
    })
}

#[pyclass(frozen, eq, hash, get_all, module = "coloredstrings.types")]
#[derive(PartialEq, Eq, Hash)]
pub struct Rgb {
    r: u8,
    g: u8,
    b: u8,
}

impl From<(u8, u8, u8)> for Rgb {
    fn from((r, g, b): (u8, u8, u8)) -> Self {
        Self { r, g, b }
    }
}

#[pymethods]
impl Rgb {
    #[new]
    pub fn new(r: &Bound<'_, PyAny>, g: &Bound<'_, PyAny>, b: &Bound<'_, PyAny>) -> PyResult<Self> {
        Ok(Self {
            r: channel(r, "Red component")?,
            g: channel(g, "Green component")?,
            b: channel(b, "Blue component")?,
        })
    }
}
#[pyclass(frozen, eq, hash, get_all, module = "coloredstrings.types")]
#[derive(PartialEq, Eq, Hash)]
pub struct Extended256 {
    index: u8,
}
#[pymethods]
impl Extended256 {
    #[new]
    pub fn new(index: &Bound<'_, PyAny>) -> PyResult<Self> {
        Ok(Self {
            index: channel(index, "Palette index")?,
        })
    }
}
#[pyclass(frozen, eq, hash, get_all, module = "coloredstrings.types")]
#[derive(PartialEq, Eq, Hash)]
pub struct Ansi16Code {
    pub start: u8,
    pub end: u8,
}
#[pymethods]
impl Ansi16Code {
    #[new]
    pub fn new(start: u8, end: u8) -> Self {
        Self { start, end }
    }
}

pub fn read(value: &Bound<'_, PyAny>) -> PyResult<coloredstrings_core::ansi::Color> {
    use coloredstrings_core::ansi::Color;
    if let Ok(rgb) = value.cast::<Rgb>() {
        let c = rgb.get();
        return Ok(Color::Rgb(c.r, c.g, c.b));
    }
    if let Ok(index) = value.cast::<Extended256>() {
        return Ok(Color::Indexed(index.get().index));
    }
    Ok(Color::Standard(code(value)?.start))
}

pub fn code(value: &Bound<'_, PyAny>) -> PyResult<Ansi16Code> {
    let obj = value.getattr(pyo3::intern!(value.py(), "value"))?;
    let code = obj.cast::<Ansi16Code>()?.get();
    Ok(Ansi16Code {
        start: code.start,
        end: code.end,
    })
}
