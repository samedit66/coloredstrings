"""Low-level ANSI helpers backed by the native renderer."""

from collections.abc import Iterable

from . import _native, types

_ESC = "\x1b["


def stylize(
    text: str,
    mode: types.ColorMode = types.ColorMode.EXTENDED_256,
    fg: types.Color | None = None,
    bg: types.Color | None = None,
    attrs: Iterable[types.Attribute] = (),
    only_visible_if_colors_enabled: bool = False,
    url: str | None = None,
) -> str:
    return _native.stylize(
        text, mode, fg, bg, attrs, only_visible_if_colors_enabled, url
    )


def code_pair(
    style: types.Attribute | types.Color,
    is_bg: bool = False,
    mode: types.ColorMode = types.ColorMode.EXTENDED_256,
) -> types.CodePair:
    assert mode != types.ColorMode.NO_COLOR

    if isinstance(style, types.Attribute):
        if style == types.Attribute.RESET:
            return types.CodePair(start=f"{_ESC}0m", end="")

        return types.CodePair(
            start=f"{_ESC}{style.value.start}m",
            end=f"{_ESC}{style.value.end}m",
        )

    return types.CodePair(*_native.color_codes(style, is_bg, mode))
