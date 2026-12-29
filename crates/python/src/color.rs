use coloredstrings_core::color;
use pyo3::prelude::*;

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

#[pyfunction]
pub fn named_colors() -> coloredstrings_core::palette::Palette {
    coloredstrings_core::palette::named_colors()
}

#[pyfunction]
pub fn rgb_from_hex_or_named_color(color: &Bound<'_, pyo3::types::PyString>) -> PyResult<Rgb> {
    let key = color.call_method0("strip")?.call_method0("lower")?;
    if let Ok(name) = key.cast::<pyo3::types::PyString>()?.to_str() {
        if name.is_ascii() {
            if let Some(rgb) = coloredstrings_core::palette::parse(name) {
                return Ok(Rgb::from(rgb));
            }
        }
    }
    Err(PyValueError::new_err(format!("Invalid hex color format or nonexistent named color: {}. Expected formats: '#RRGGBB', 'RRGGBB', '#RGB', 'RGB', or with '0x' prefix.", color.repr()?)))
}

#[pyfunction]
pub fn color_codes(
    value: &Bound<'_, PyAny>,
    background: bool,
    depth: u8,
) -> PyResult<(String, String)> {
    let mut frame = coloredstrings_core::ansi::Frame::new();
    frame.color(read(value)?, background, depth);
    Ok((frame.start, frame.end))
}

// The legacy conversion functions clamp channel values, unlike StyleBuilder.rgb.
fn clamped(value: &Bound<'_, PyAny>) -> PyResult<u8> {
    if value.ge(255)? {
        Ok(255)
    } else if value.lt(0)? {
        Ok(0)
    } else {
        value.extract()
    }
}

#[pyfunction]
pub fn palette(r: &Bound<'_, PyAny>, g: &Bound<'_, PyAny>, b: &Bound<'_, PyAny>) -> PyResult<u8> {
    Ok(color::palette(clamped(r)?, clamped(g)?, clamped(b)?))
}

#[pyfunction]
#[pyo3(signature=(code,eps=1e-9))]
pub fn ansi16(code: i64, eps: f64) -> i64 {
    color::ansi16(code, eps)
}

#[pyfunction]
pub fn rgb_to_ansi_16(
    r: &Bound<'_, PyAny>,
    g: &Bound<'_, PyAny>,
    b: &Bound<'_, PyAny>,
) -> PyResult<i64> {
    Ok(ansi16(palette(r, g, b)?.into(), 1e-9))
}
