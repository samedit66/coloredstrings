use super::StyleBase;
use pyo3::{
    exceptions::PyRuntimeError,
    ffi,
    prelude::*,
    types::{PyString, PyTuple, PyType},
};
use std::ptr;

// CPython calls this with live borrowed arguments and an attached thread.
// Never unwind across the C ABI, including when a Python callback fails.
pub(super) unsafe extern "C" fn call(
    raw: *mut ffi::PyObject,
    args: *const *mut ffi::PyObject,
    nargs: usize,
    names: *mut ffi::PyObject,
) -> *mut ffi::PyObject {
    let py = unsafe { Python::assume_attached() };
    let result = std::panic::catch_unwind(|| -> PyResult<_> {
        let obj = unsafe { Borrowed::from_ptr(py, raw) };
        // SAFETY: this slot is only installed for subclasses of StyleBase.
        let style = unsafe { obj.cast_unchecked::<StyleBase>() };
        if names.is_null() && unsafe { ffi::PyVectorcall_NARGS(nargs) } == 1 {
            let arg = unsafe { Borrowed::from_ptr(py, *args) };
            if let Ok(text) = arg.cast_exact::<PyString>() {
                if let Some(Some(codes)) = style.get().codes.get() {
                    if let Some(plain) = &codes.plain {
                        if let Some(out) = plain.render(&text)? {
                            return Ok(out.into_ptr());
                        }
                    }
                }
                if let Some(result) = StyleBase::render_one(&style, &text)? {
                    return Ok(result.into_ptr());
                }
            }
        }
        let fallback = style.getattr(pyo3::intern!(py, "_call_python"))?;
        Ok(unsafe { ffi::PyObject_Vectorcall(fallback.as_ptr(), args, nargs, names) })
    });
    let err = match result {
        Ok(Ok(value)) => return value,
        Ok(Err(err)) => err,
        Err(_) => PyRuntimeError::new_err("native style call panicked"),
    };
    err.restore(py);
    ptr::null_mut()
}

#[pyfunction]
pub fn builder_type<'py>(base: &Bound<'py, PyType>) -> PyResult<Bound<'py, PyType>> {
    let py = base.py();
    let sample = Bound::new(py, StyleBase::empty())?;
    if !base.is_subclass_of::<StyleBase>()? {
        return Err(pyo3::exceptions::PyTypeError::new_err(
            "expected a StyleBase subclass",
        ));
    }
    // PyO3 stores the Rust payload inline at the same offset for every
    // subclass. Measure that offset instead of assuming a PyObject header size.
    let offset = ptr::addr_of!(sample.get().vector) as isize - sample.as_ptr() as isize;
    let mut members = [
        ffi::PyMemberDef {
            name: c"__vectorcalloffset__".as_ptr(),
            type_code: ffi::Py_T_PYSSIZET,
            flags: ffi::Py_READONLY,
            offset,
            doc: ptr::null(),
        },
        ffi::PyMemberDef::default(),
    ];
    let mut slots = [
        ffi::PyType_Slot {
            slot: ffi::Py_tp_members,
            pfunc: members.as_mut_ptr().cast(),
        },
        ffi::PyType_Slot {
            slot: ffi::Py_tp_call,
            pfunc: ffi::PyVectorcall_Call as *mut _,
        },
        ffi::PyType_Slot {
            slot: 0,
            pfunc: ptr::null_mut(),
        },
    ];
    let mut spec = ffi::PyType_Spec {
        name: c"coloredstrings.style_builder.StyleBuilder".as_ptr(),
        basicsize: 0,
        itemsize: 0,
        flags: (ffi::Py_TPFLAGS_DEFAULT
            | ffi::Py_TPFLAGS_BASETYPE
            | ffi::Py_TPFLAGS_HAVE_VECTORCALL) as _,
        slots: slots.as_mut_ptr(),
    };
    let bases = PyTuple::new(py, [base])?;
    // The specification, slot and member arrays stay alive during type creation.
    let ty = unsafe {
        Bound::from_owned_ptr_or_err(py, ffi::PyType_FromSpecWithBases(&mut spec, bases.as_ptr()))?
    };
    Ok(ty.cast_into()?)
}
