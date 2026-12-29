//! Recognize only complete CSI, OSC and short ESC sequences.
//! Keep incomplete sequences intact, including arbitrary Unicode around them.
use pyo3::{prelude::*, types::PyString};

fn escape_len(bytes: &[u8]) -> Option<usize> {
    let (kind, rest) = match bytes {
        [0x1b, b'[', tail @ ..] | [0xc2, 0x9b, tail @ ..] => (b'[', tail),
        [0x1b, b']', tail @ ..] | [0xc2, 0x9d, tail @ ..] => (b']', tail),
        [0x1b, 0x20..=0x2f, tail @ ..] => (b' ', tail),
        [0x1b, b'0'..=b'Z' | b'\\' | b'^'..=b'`' | b'c', ..] => return Some(2),
        _ => return None,
    };
    if kind == b']' {
        for (i, byte) in rest.iter().enumerate() {
            match byte {
                7 => return Some(i + 3),
                27 => return (rest.get(i + 1) == Some(&b'\\')).then_some(i + 4),
                0xc2 if rest.get(i + 1) == Some(&0x9c) => return Some(i + 4),
                _ => (),
            }
        }
        return None;
    }
    let mut i = 0;
    if kind == b'[' {
        while matches!(rest.get(i), Some(0x30..=0x3f)) {
            i += 1;
        }
    }
    while matches!(rest.get(i), Some(0x20..=0x2f)) {
        i += 1;
    }
    let first = if kind == b'[' { 0x40 } else { 0x30 };
    (first..=0x7e).contains(rest.get(i)?).then_some(i + 3)
}

#[pyfunction]
pub fn strip_ansi<'py>(text: &Bound<'py, PyString>) -> PyResult<Bound<'py, PyString>> {
    let py = text.py();
    let encoded;
    let bytes = match text.to_str() {
        Ok(s) => s.as_bytes(),
        Err(_) => {
            encoded = text.call_method1("encode", ("utf-8", "surrogatepass"))?;
            encoded.cast::<pyo3::types::PyBytes>()?.as_bytes()
        }
    };
    let mut out = Vec::new();
    let mut start = 0;
    let mut i = 0;
    while i < bytes.len() {
        if matches!(bytes[i], 27 | 0xc2) {
            if let Some(len) = escape_len(&bytes[i..]) {
                out.extend_from_slice(&bytes[start..i]);
                i += len;
                start = i;
                continue;
            }
        }
        i += 1;
    }
    if start == 0 {
        return Ok(text.clone());
    }
    out.extend_from_slice(&bytes[start..]);
    Ok(pyo3::types::PyBytes::new(py, &out)
        .call_method1("decode", ("utf-8", "surrogatepass"))?
        .cast_into()?)
}
