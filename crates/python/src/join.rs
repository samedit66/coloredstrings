use pyo3::{exceptions::PyOverflowError, ffi, prelude::*, types::PyString};

// PyUnicode_New requires the smallest storage class that fits the result.
// PyO3 exposes the character width but not the ASCII flag on every CPython.
#[inline]
pub fn join<'py>(parts: [&Bound<'py, PyString>; 3]) -> PyResult<Bound<'py, PyAny>> {
    let py = parts[0].py();
    let mut total = 0isize;
    let mut width = 1;
    let mut lengths = [0; 3];
    for (part, len) in parts.iter().zip(&mut lengths) {
        *len = part.code_point_len()? as isize;
        total = total
            .checked_add(*len)
            .ok_or_else(|| PyOverflowError::new_err("styled string too long"))?;
        // SAFETY: all parts are live Python strings.
        width = width.max(unsafe { ffi::PyUnicode_KIND(part.as_ptr()) });
    }
    // SAFETY: the inputs stay alive and immutable throughout. For width 1,
    // character lengths equal byte lengths. The result is a fresh, unshared
    // string (text is nonempty), filled completely before returning to Python.
    unsafe {
        if width == 1 {
            let bytes = std::array::from_fn::<_, 3, _>(|i| {
                std::slice::from_raw_parts(
                    ffi::PyUnicode_1BYTE_DATA(parts[i].as_ptr()),
                    lengths[i] as usize,
                )
            });
            #[cfg(not(Py_3_14))]
            let ascii = parts
                .iter()
                .all(|s| ffi::PyUnicode_IS_ASCII(s.as_ptr()) != 0);
            #[cfg(Py_3_14)]
            // Since 3.14 the ASCII flag isn't exposed by PyO3. For long
            // one-byte strings, compare CPython's cached UTF-8 length with
            // the number of characters instead of rescanning every byte.
            let ascii = {
                let mut ascii = true;
                for (s, buf) in parts.iter().zip(bytes) {
                    ascii &= if buf.len() <= 64 {
                        buf.is_ascii()
                    } else {
                        s.to_str()?.len() == buf.len()
                    };
                }
                ascii
            };
            let max = if ascii { 127 } else { 255 };
            let result = Bound::from_owned_ptr_or_err(py, ffi::PyUnicode_New(total, max))?;
            let mut dst = ffi::PyUnicode_1BYTE_DATA(result.as_ptr());
            for part in bytes {
                std::ptr::copy_nonoverlapping(part.as_ptr(), dst, part.len());
                dst = dst.add(part.len());
            }
            return Ok(result);
        }
        let max = if width == 2 { 0xffff } else { 0x10ffff };
        let result = Bound::from_owned_ptr_or_err(py, ffi::PyUnicode_New(total, max))?;
        let mut offset = 0;
        for (part, len) in parts.iter().zip(lengths) {
            if ffi::PyUnicode_CopyCharacters(result.as_ptr(), offset, part.as_ptr(), 0, len) < 0 {
                return Err(PyErr::fetch(py));
            }
            offset += len;
        }
        Ok(result)
    }
}
