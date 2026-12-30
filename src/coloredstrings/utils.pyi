from ._native import rgb_from_hex_or_named_color as rgb_from_hex_or_named_color

_NAMED_COLORS: dict[str, tuple[int, int, int]]

def strip_ansi(colored_text: str) -> str:
    """Remove CSI, terminated OSC and short terminal escape sequences."""
