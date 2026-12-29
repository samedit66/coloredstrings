"""Colorama constants and native Windows ANSI setup."""

import sys

from .._native import sgr as _sgr


def just_fix_windows_console() -> None:
    """Enable ANSI on Windows console outputs without replacing Python streams."""
    if sys.platform == "win32":
        from .._native import enable_windows_vt

        enable_windows_vt(sys.stdout)
        enable_windows_vt(sys.stderr)


class Fore:
    BLACK = _sgr(30)
    RED = _sgr(31)
    GREEN = _sgr(32)
    YELLOW = _sgr(33)
    BLUE = _sgr(34)
    MAGENTA = _sgr(35)
    CYAN = _sgr(36)
    WHITE = _sgr(37)
    LIGHTBLACK_EX = _sgr(90)
    LIGHTRED_EX = _sgr(91)
    LIGHTGREEN_EX = _sgr(92)
    LIGHTYELLOW_EX = _sgr(93)
    LIGHTBLUE_EX = _sgr(94)
    LIGHTMAGENTA_EX = _sgr(95)
    LIGHTCYAN_EX = _sgr(96)
    LIGHTWHITE_EX = _sgr(97)
    RESET = _sgr(39)


class Back:
    BLACK = _sgr(40)
    RED = _sgr(41)
    GREEN = _sgr(42)
    YELLOW = _sgr(43)
    BLUE = _sgr(44)
    MAGENTA = _sgr(45)
    CYAN = _sgr(46)
    WHITE = _sgr(47)
    LIGHTBLACK_EX = _sgr(100)
    LIGHTRED_EX = _sgr(101)
    LIGHTGREEN_EX = _sgr(102)
    LIGHTYELLOW_EX = _sgr(103)
    LIGHTBLUE_EX = _sgr(104)
    LIGHTMAGENTA_EX = _sgr(105)
    LIGHTCYAN_EX = _sgr(106)
    LIGHTWHITE_EX = _sgr(107)
    RESET = _sgr(49)


class Style:
    BRIGHT = _sgr(1)
    DIM = _sgr(2)
    NORMAL = _sgr(22)
    RESET_ALL = _sgr(0)
