use super::{named, parameter, rgb, RESET};
use coloredstrings_core::{ansi::push_sgr, color::hex_rgb};
use pyo3::{
    exceptions::{PyAttributeError, PyKeyError},
    prelude::*,
    types::PyString,
};
use std::fmt::Write;

#[pyfunction]
pub fn sgr(code: u8) -> String {
    let mut out = String::with_capacity(6);
    push_sgr(&mut out, code);
    out
}

#[pyfunction]
pub fn blessed_prefix(name: &str) -> PyResult<String> {
    let error = || PyAttributeError::new_err(name.to_owned());
    let (mut front, back) = if let Some(bg) = name.strip_prefix("on_") {
        ("", Some(bg))
    } else if let Some((fg, bg)) = name.split_once("_on_") {
        (fg, Some(bg))
    } else {
        (name, None)
    };
    let mut result = String::new();
    while !front.is_empty() {
        if let Some(n) = named(front) {
            push_sgr(&mut result, n);
            break;
        }
        let (word, rest) = front.split_once('_').unwrap_or((front, ""));
        let n = match word {
            "bold" => 1,
            "dim" => 2,
            "italic" => 3,
            "underline" => 4,
            "blink" => 5,
            "reverse" => 7,
            _ => return Err(error()),
        };
        push_sgr(&mut result, n);
        front = rest;
    }
    if let Some(bg) = back {
        push_sgr(&mut result, named(bg).ok_or_else(error)? + 10);
    }
    if result.is_empty() {
        return Err(error());
    }
    Ok(result)
}

#[pyfunction]
pub fn blessed_text<'py>(
    prefix: &Bound<'py, PyString>,
    text: &Bound<'py, PyString>,
) -> PyResult<Bound<'py, PyAny>> {
    if prefix.is_empty()? {
        return Ok(text.clone().into_any());
    }
    let close = pyo3::intern!(text.py(), "\x1b[m");
    let restored;
    let body = if crate::contains(text, 27)? {
        restored = crate::Restore::new(close, prefix)?.apply(text)?;
        &restored
    } else {
        text
    };
    crate::join::join([prefix, body, close])
}

fn rich_color(out: &mut String, name: &str, bg: bool) -> PyResult<()> {
    parameter(out);
    if let Some(code) = named(name) {
        write!(out, "{}", code + if bg { 10 } else { 0 }).unwrap();
    } else if let Some(value) = hex_rgb(name).filter(|_| name.starts_with('#') && name.len() == 7) {
        rgb(out, bg, value);
    } else {
        return Err(PyKeyError::new_err(name.to_owned()));
    }
    Ok(())
}

#[pyfunction]
pub fn rich_text<'py>(
    body: &Bound<'py, PyString>,
    style: &str,
    no_color: bool,
) -> PyResult<Bound<'py, PyAny>> {
    const ATTRS: [&str; 9] = [
        "bold",
        "dim",
        "italic",
        "underline",
        "blink",
        "",
        "reverse",
        "conceal",
        "strike",
    ];
    let mut active = [false; 9];
    let mut fg = None;
    let mut bg = None;
    let mut words = style.split_ascii_whitespace();
    while let Some(word) = words.next() {
        if word == "on" {
            bg = words.next();
        } else if let Some(i) = ATTRS.iter().position(|&s| s == word) {
            active[i] = true;
        } else {
            fg = Some(word);
        }
    }
    let mut out = String::with_capacity(64);
    for (i, on) in active.into_iter().enumerate() {
        if on {
            parameter(&mut out);
            out.push(char::from(b'1' + i as u8));
        }
    }
    if !no_color {
        if let Some(name) = fg {
            rich_color(&mut out, name, false)?;
        }
        if let Some(name) = bg {
            rich_color(&mut out, name, true)?;
        }
    }
    if out.is_empty() || body.is_empty()? {
        return Ok(body.clone().into_any());
    }
    out.push('m');
    if !crate::contains(body, b'\n')? {
        return super::wrap(out, body, RESET);
    }
    let encoded = crate::unicode::encode(body)?;
    let mut result = Vec::new();
    for (i, line) in encoded.as_bytes().split(|&c| c == b'\n').enumerate() {
        if i > 0 {
            result.push(b'\n');
        }
        if !line.is_empty() {
            result.extend_from_slice(out.as_bytes());
            result.extend_from_slice(line);
            result.extend_from_slice(RESET.as_bytes());
        }
    }
    Ok(crate::unicode::decode(body.py(), &result)?.into_any())
}
