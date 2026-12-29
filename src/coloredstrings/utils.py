from . import _native
from ._native import rgb_from_hex_or_named_color as rgb_from_hex_or_named_color

_NAMED_COLORS = _native.named_colors()


def strip_ansi(colored_text: str) -> str:
    """Remove CSI, terminated OSC and short terminal escape sequences."""
    return _native.strip_ansi(colored_text)
