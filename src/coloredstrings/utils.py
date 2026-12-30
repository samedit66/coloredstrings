from . import _native
from ._native import rgb_from_hex_or_named_color as rgb_from_hex_or_named_color

_NAMED_COLORS: dict[str, tuple[int, int, int]]


def __getattr__(name: str) -> dict[str, tuple[int, int, int]]:
    global _NAMED_COLORS
    if name != "_NAMED_COLORS":
        raise AttributeError(name)
    _NAMED_COLORS = _native.named_colors()
    return _NAMED_COLORS


def strip_ansi(colored_text: str) -> str:
    """Remove CSI, terminated OSC and short terminal escape sequences."""
    return _native.strip_ansi(colored_text)
