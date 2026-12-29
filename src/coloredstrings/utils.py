from . import _native, types

_NAMED_COLORS = _native.named_colors()


def strip_ansi(colored_text: str) -> str:
    """Remove CSI, terminated OSC and short terminal escape sequences."""
    return _native.strip_ansi(colored_text)


def rgb_from_hex_or_named_color(color: str) -> types.Rgb:
    s = color.strip().lower()

    # First check if it can be interpreted as a name for a color
    named_color = _NAMED_COLORS.get(s)
    if named_color is not None:
        return types.Rgb(*named_color)

    rgb = _native.hex_rgb(s) if s.isascii() else None
    if rgb is None:
        raise ValueError(
            f"Invalid hex color format or nonexistent named color: {color!r}. "
            "Expected formats: '#RRGGBB', 'RRGGBB', '#RGB', 'RGB', or with '0x' prefix."
        )

    return types.Rgb(*rgb)
