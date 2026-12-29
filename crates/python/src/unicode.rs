use pyo3::{
    prelude::*,
    types::{PyBytes, PyString},
};

pub fn encode<'py>(text: &Bound<'py, PyString>) -> PyResult<Bound<'py, PyBytes>> {
    Ok(text
        .call_method1("encode", ("utf-8", "surrogatepass"))?
        .cast_into()?)
}

pub fn decode<'py>(py: Python<'py>, bytes: &[u8]) -> PyResult<Bound<'py, PyString>> {
    // SAFETY: the slice remains live for the call. CPython returns a new
    // Unicode reference or an exception. Avoid copying via a Python bytes object.
    unsafe {
        Bound::from_owned_ptr_or_err(
            py,
            pyo3::ffi::PyUnicode_DecodeUTF8(
                bytes.as_ptr().cast(),
                bytes.len() as isize,
                c"surrogatepass".as_ptr(),
            ),
        )
        .and_then(|value| Ok(value.cast_into::<PyString>()?))
    }
}

#[pyfunction]
pub fn strip_ansi<'py>(text: &Bound<'py, PyString>) -> PyResult<Bound<'py, PyString>> {
    let py = text.py();
    let encoded;
    let bytes = match text.to_str() {
        Ok(s) => s.as_bytes(),
        Err(_) => {
            encoded = encode(text)?;
            encoded.as_bytes()
        }
    };
    match coloredstrings_core::strip::strip(bytes) {
        Some(out) => decode(py, &out),
        None => Ok(text.clone()),
    }
}
