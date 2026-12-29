import io
import logging
import os
import sys
from unittest.mock import patch

import pytest

from coloredstrings import ColorMode, StyleBuilder
from coloredstrings.logger import ColoredFormatter


@pytest.mark.parametrize("colored_first", [True, False])
def test_color_is_local_to_the_handler(monkeypatch, colored_first):
    from coloredstrings import logger

    red = StyleBuilder(mode=ColorMode.ANSI_16).red
    monkeypatch.setitem(logger._DEFAULT_LEVEL_COLORS, logging.ERROR, red)
    console, log_file = io.StringIO(), io.StringIO()
    colored = logging.StreamHandler(console)
    plain = logging.StreamHandler(log_file)
    fmt = "%(levelname)s %(message)s"
    colored.setFormatter(
        ColoredFormatter(fmt, colorize_msg=True, mode=ColorMode.ANSI_16)
    )
    plain.setFormatter(logging.Formatter(fmt))
    record = logging.LogRecord("app", logging.ERROR, "", 0, "error %s", ("42",), None)
    for handler in (colored, plain) if colored_first else (plain, colored):
        handler.handle(record)
    assert console.getvalue() == f"{red('ERROR')} {red('error 42')}\n"
    assert log_file.getvalue() == "ERROR error 42\n"
    assert (record.levelname, record.msg, record.args) == ("ERROR", "error %s", ("42",))


@pytest.mark.parametrize("mode", [ColorMode.NO_COLOR, ColorMode.ANSI_16])
def test_formatter_explicit_mode(mode: ColorMode) -> None:
    record = logging.LogRecord("app", logging.ERROR, "", 0, "error %s", ("42",), None)
    formatter = ColoredFormatter(
        "%(levelname)s %(message)s", colorize_msg=True, mode=mode
    )
    result = formatter.format(record)
    assert ("\x1b[" in result) == (mode != ColorMode.NO_COLOR)
    from coloredstrings import strip_ansi

    assert strip_ansi(result) == "ERROR error 42"
    assert (record.levelname, record.msg, record.args) == ("ERROR", "error %s", ("42",))


@pytest.mark.parametrize("tty", [True, False])
@patch.dict(os.environ, {"TERM": "xterm"}, clear=True)
def test_formatter_defaults_to_stderr(monkeypatch, tty):
    stdout, stderr = io.StringIO(), io.StringIO()
    monkeypatch.setattr(stdout, "isatty", lambda: not tty)
    monkeypatch.setattr(stderr, "isatty", lambda: tty)
    monkeypatch.setattr(sys, "stdout", stdout)
    monkeypatch.setattr(sys, "stderr", stderr)
    handler = logging.StreamHandler()
    handler.setFormatter(ColoredFormatter("%(levelname)s"))
    handler.handle(logging.LogRecord("app", logging.ERROR, "", 0, "test", (), None))
    assert ("\x1b[" in stderr.getvalue()) == tty
    assert (stderr.getvalue().strip() == "ERROR") == (not tty)


@patch.dict(os.environ, {"TERM": "xterm"}, clear=True)
def test_formatter_uses_custom_stream_unless_mode_is_explicit(monkeypatch):
    terminal = io.StringIO()
    monkeypatch.setattr(terminal, "isatty", lambda: True)
    monkeypatch.setattr(sys, "stderr", terminal)
    output = io.StringIO()
    record = logging.LogRecord("app", logging.ERROR, "", 0, "test", (), None)
    fmt = "%(levelname)s"
    assert ColoredFormatter(fmt, stream=output).format(record) == "ERROR"
    forced = ColoredFormatter(fmt, stream=output, mode=ColorMode.ANSI_16)
    assert "\x1b[" in forced.format(record)
    assert (
        ColoredFormatter(fmt, stream=terminal, mode=ColorMode.NO_COLOR).format(record)
        == "ERROR"
    )
