//! Enable ANSI output on an existing Windows screen buffer. Never wrap a stream.
use pyo3::prelude::*;
use windows_sys::Win32::{
    Foundation::HANDLE,
    System::Console::{
        GetConsoleMode, GetConsoleScreenBufferInfo, SetConsoleMode, CONSOLE_SCREEN_BUFFER_INFO,
        ENABLE_PROCESSED_OUTPUT, ENABLE_VIRTUAL_TERMINAL_PROCESSING,
    },
};

/// None means the stream is not a console output. False means setup failed.
#[pyfunction]
pub fn enable_windows_vt(stream: &Bound<'_, PyAny>) -> Option<bool> {
    // Follow the actual Python stream, which may have been redirected since startup.
    let fd = stream.call_method0("fileno").ok()?;
    let handle = stream
        .py()
        .import("msvcrt")
        .ok()?
        .call_method1("get_osfhandle", (fd,))
        .ok()?
        .extract::<isize>()
        .ok()? as HANDLE;
    let mut info = CONSOLE_SCREEN_BUFFER_INFO::default();
    let mut mode = 0;
    // SAFETY: the stream owns the borrowed handle. Win32 validates it and writes
    // only into the supplied structures. GetConsoleMode alone also accepts input.
    unsafe {
        if GetConsoleScreenBufferInfo(handle, &mut info) == 0 {
            return None;
        }
        if GetConsoleMode(handle, &mut mode) == 0 {
            return Some(false);
        }
        let required = mode | ENABLE_PROCESSED_OUTPUT | ENABLE_VIRTUAL_TERMINAL_PROCESSING;
        Some(required == mode || SetConsoleMode(handle, required) != 0)
    }
}
