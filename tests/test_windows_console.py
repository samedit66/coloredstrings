import os
import subprocess
import sys
from io import StringIO
from unittest.mock import Mock, call

import pytest

from coloredstrings import ColorMode, StyleBuilder, _native
from coloredstrings.compat.colorama import just_fix_windows_console


def test_console_setup_is_explicit_and_repeatable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    out, err = StringIO(), StringIO()
    enable = Mock(side_effect=[False, True, None, None])
    monkeypatch.setattr(_native, "enable_windows_vt", enable, raising=False)
    monkeypatch.setattr(sys, "stdout", out)
    monkeypatch.setattr(sys, "stderr", err)
    monkeypatch.setattr(sys, "platform", "win32")
    just_fix_windows_console()
    just_fix_windows_console()
    assert enable.call_args_list == [call(out), call(err)] * 2
    assert sys.stdout is out and sys.stderr is err


def test_console_setup_is_inert_elsewhere(monkeypatch: pytest.MonkeyPatch) -> None:
    enable = Mock()
    monkeypatch.setattr(_native, "enable_windows_vt", enable, raising=False)
    monkeypatch.setattr(sys, "platform", "linux")
    just_fix_windows_console()
    enable.assert_not_called()


def test_windows_setup_per_builder(monkeypatch: pytest.MonkeyPatch) -> None:
    enable = Mock(side_effect=[False, True, None])
    stream = StringIO()
    monkeypatch.setattr(_native, "enable_windows_vt", enable, raising=False)
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(sys, "argv", ["app"])
    monkeypatch.setenv("FORCE_COLOR", "0")
    assert StyleBuilder.for_stream(stream).mode == ColorMode.NO_COLOR
    enable.assert_not_called()
    monkeypatch.setenv("FORCE_COLOR", "3")
    assert StyleBuilder.for_stream(stream).red("x") == "x"
    style = StyleBuilder.for_stream(stream).red
    assert style("x") == style("x") == "\033[31mx\033[39m"
    assert StyleBuilder.for_stream(stream).mode == ColorMode.TRUE_COLOR
    assert enable.call_args_list == [call(stream)] * 3


@pytest.mark.skipif(sys.platform != "win32", reason="requires a Windows console")
def test_windows_console_buffer() -> None:
    # CI captures both output streams. Open the child's own screen buffer and
    # keep the pipes for diagnostics. Never change the parent console's mode.
    script = r"""
import ctypes
import io
import msvcrt
import os
import sys

kernel = ctypes.WinDLL("kernel32", use_last_error=True)
console = io.FileIO(os.open("CONOUT$", os.O_RDWR), "w")
handle = ctypes.c_void_p(msvcrt.get_osfhandle(console.fileno()))

def mode():
    value = ctypes.c_uint32()
    if not kernel.GetConsoleMode(handle, ctypes.byref(value)):
        raise ctypes.WinError(ctypes.get_last_error())
    return value.value

def disable():
    assert kernel.SetConsoleMode(handle, mode() & ~4)
    assert not mode() & 4

disable()
initial = mode()
pipe = sys.stdout
sys.stdout = console
import coloredstrings as cs
assert mode() == initial
assert cs.red("x") == "\033[31mx\033[39m"
assert mode() == initial | 5

# Check the actual screen buffer. Literal escape codes would occupy the first cell.
text = cs.red("x")
count = ctypes.c_uint32()
cell = ctypes.create_unicode_buffer(2)
assert kernel.SetConsoleCursorPosition(handle, 0)
assert kernel.WriteConsoleW(handle, text, len(text), ctypes.byref(count), None)
assert kernel.ReadConsoleOutputCharacterW(handle, cell, 1, 0, ctypes.byref(count))
assert count.value == 1 and cell.value == "x"

from coloredstrings.compat.colorama import just_fix_windows_console
disable()
sys.stdout = pipe
stderr = sys.stderr
just_fix_windows_console()
assert mode() == initial
assert cs.StyleBuilder.for_stream(pipe).mode == cs.ColorMode.NO_COLOR
sys.stderr = console
just_fix_windows_console()
just_fix_windows_console()
assert mode() == initial | 5
assert sys.stdout is pipe and sys.stderr is console
sys.stderr = stderr
disable()
assert cs.StyleBuilder.for_stream(console).red("x") == "\033[31mx\033[39m"
assert mode() == initial | 5
console.close()
"""
    env = dict(os.environ, TERM="xterm-256color")
    for key in ("NO_COLOR", "FORCE_COLOR", "CLICOLOR", "CLICOLOR_FORCE"):
        env.pop(key, None)
    result = subprocess.run(
        [sys.executable, "-c", script],
        creationflags=0x10,  # CREATE_NEW_CONSOLE
        env=env,
        capture_output=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stderr.decode(errors="replace")
