//! Formatting conventions for the experimental compatibility modules.
//! Stream selection and file I/O stay at the Python boundary.
mod chalk;
mod terminal;
use coloredstrings_core::ansi::push_sgr;
use pyo3::{
    exceptions::{PyKeyError, PyValueError},
    prelude::*,
    types::{PyList, PyString, PyTuple},
};
use std::fmt::Write;

const RESET: &str = "\x1b[0m";

fn named(name: &str) -> Option<u8> {
    let base = name.strip_prefix("bright_").unwrap_or(name);
    let code = match base {
        "black" => 30,
        "red" => 31,
        "green" => 32,
        "yellow" => 33,
        "blue" => 34,
        "magenta" => 35,
        "cyan" => 36,
        "white" => 37,
        _ => return None,
    };
    Some(if name == base { code } else { code + 60 })
}

fn term_name(name: &str) -> Option<u8> {
    match name {
        "grey" => Some(30),
        "light_grey" => Some(37),
        "dark_grey" => Some(90),
        "white" => Some(97),
        _ if name.starts_with("bright_") => None,
        _ => match name.strip_prefix("light_") {
            Some(c) => named(c).filter(|n| (31..=36).contains(n)).map(|n| n + 60),
            None => named(name),
        },
    }
}

fn rgb(out: &mut String, bg: bool, (r, g, b): (u8, u8, u8)) {
    out.push_str(if bg { "48;2;" } else { "38;2;" });
    write!(out, "{r};{g};{b}").unwrap();
}

fn write_color(out: &mut String, v: &Bound<'_, PyAny>, bg: bool, term: bool) -> PyResult<()> {
    if let Ok(tuple) = v.cast::<PyTuple>() {
        if let Ok(channels) = tuple.extract::<(u8, u8, u8)>() {
            rgb(out, bg, channels);
            return Ok(());
        }
    } else if let Ok(s) = v.cast::<PyString>() {
        let name = s.to_str()?;
        let code = if term {
            let key = if bg {
                name.strip_prefix("on_")
            } else {
                Some(name)
            };
            key.and_then(term_name)
                .ok_or_else(|| PyKeyError::new_err(name.to_owned()))?
        } else if name == "reset" {
            39
        } else {
            named(name).ok_or_else(|| PyValueError::new_err(format!("Unknown color {name:?}")))?
        };
        write!(out, "{}", code + if bg { 10 } else { 0 }).unwrap();
        return Ok(());
    } else if !term {
        if let Ok(index) = v.extract::<u8>() {
            write!(out, "{};5;{index}", if bg { 48 } else { 38 }).unwrap();
            return Ok(());
        }
    }
    Err(PyValueError::new_err(format!("Unknown color {v}")))
}

fn wrap<'py>(mut out: String, text: &Bound<'py, PyAny>, end: &str) -> PyResult<Bound<'py, PyAny>> {
    let py = text.py();
    let s = text.str()?;
    if let Ok(body) = s.to_str() {
        out.push_str(body);
        out.push_str(end);
        return Ok(PyString::new(py, &out).into_any());
    }
    // Preserve lone surrogates instead of converting them to replacement characters.
    crate::join::join([&PyString::new(py, &out), &s, &PyString::new(py, end)])
}

#[pyfunction]
#[pyo3(signature=(text,fg=None,bg=None,bold=None,dim=None,underline=None,overline=None,italic=None,blink=None,reverse=None,strikethrough=None,reset=true))]
#[allow(clippy::too_many_arguments)]
fn click_style<'py>(
    text: &Bound<'py, PyAny>,
    fg: Option<&Bound<'py, PyAny>>,
    bg: Option<&Bound<'py, PyAny>>,
    bold: Option<bool>,
    dim: Option<bool>,
    underline: Option<bool>,
    overline: Option<bool>,
    italic: Option<bool>,
    blink: Option<bool>,
    reverse: Option<bool>,
    strikethrough: Option<bool>,
    reset: bool,
) -> PyResult<Bound<'py, PyAny>> {
    let mut out = String::with_capacity(80);
    for (v, background) in [(fg, false), (bg, true)] {
        if let Some(v) = v {
            out.push_str("\x1b[");
            write_color(&mut out, v, background, false)?;
            out.push('m');
        }
    }
    for (flag, on, off) in [
        (bold, 1, 22),
        (dim, 2, 22),
        (underline, 4, 24),
        (overline, 53, 55),
        (italic, 3, 23),
        (blink, 5, 25),
        (reverse, 7, 27),
        (strikethrough, 9, 29),
    ] {
        if let Some(flag) = flag {
            push_sgr(&mut out, if flag { on } else { off });
        }
    }
    wrap(out, text, if reset { RESET } else { "" })
}

fn parameter(out: &mut String) {
    if out.is_empty() {
        out.push_str("\x1b[")
    } else {
        out.push(';')
    }
}

fn attr(out: &mut String, value: &Bound<'_, PyAny>) -> PyResult<()> {
    let name = value.cast::<PyString>()?.to_str()?;
    let code = match name {
        "bold" => '1',
        "dark" => '2',
        "italic" => '3',
        "underline" => '4',
        "blink" => '5',
        "reverse" => '7',
        "concealed" => '8',
        "strike" => '9',
        _ => return Err(PyKeyError::new_err(name.to_owned())),
    };
    parameter(out);
    out.push(code);
    Ok(())
}

#[pyfunction]
#[pyo3(signature=(text,color,on_color,attrs))]
fn term_style<'py>(
    text: &Bound<'py, PyAny>,
    color: Option<&Bound<'py, PyAny>>,
    on_color: Option<&Bound<'py, PyAny>>,
    attrs: Option<&Bound<'py, PyAny>>,
) -> PyResult<Bound<'py, PyAny>> {
    let mut out = String::with_capacity(80);
    if let Some(attrs) = attrs {
        if let Ok(items) = attrs.cast_exact::<PyList>() {
            for value in items.iter() {
                attr(&mut out, &value)?;
            }
        } else {
            for value in attrs.try_iter()? {
                attr(&mut out, &value?)?;
            }
        }
    }
    for (value, bg) in [(color, false), (on_color, true)] {
        if let Some(v) = value {
            parameter(&mut out);
            write_color(&mut out, v, bg, true)?;
        }
    }
    if !out.is_empty() {
        out.push('m');
    }
    wrap(out, text, RESET)
}

pub fn register(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<chalk::Chalk>()?;
    m.add_function(wrap_pyfunction!(terminal::sgr, m)?)?;
    m.add_function(wrap_pyfunction!(terminal::blessed_prefix, m)?)?;
    m.add_function(wrap_pyfunction!(terminal::blessed_text, m)?)?;
    m.add_function(wrap_pyfunction!(terminal::rich_text, m)?)?;
    m.add_function(wrap_pyfunction!(click_style, m)?)?;
    m.add_function(wrap_pyfunction!(term_style, m)?)?;
    Ok(())
}
