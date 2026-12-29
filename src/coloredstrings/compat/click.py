"""Click-style string formatting without a CLI context."""

from functools import lru_cache

from ..utils import strip_ansi as unstyle
from ._ansi import RESET, RGB, color, sgr

__all__ = ["style", "unstyle"]


def _paint(value: str | int | RGB, background: bool) -> str:
    if value == "reset":
        return sgr(49 if background else 39)
    try:
        return sgr(color(value, background))
    except KeyError:
        raise ValueError(f"Unknown color {value!r}") from None


def style(
    text: object,
    fg: str | int | RGB | None = None,
    bg: str | int | RGB | None = None,
    bold: bool | None = None,
    dim: bool | None = None,
    underline: bool | None = None,
    overline: bool | None = None,
    italic: bool | None = None,
    blink: bool | None = None,
    reverse: bool | None = None,
    strikethrough: bool | None = None,
    reset: bool = True,
) -> str:
    prefix = _prefix(
        fg, bg, bold, dim, underline, overline, italic, blink, reverse, strikethrough
    )
    return prefix + str(text) + (RESET if reset else "")


@lru_cache(maxsize=256)
def _prefix(
    fg: str | int | RGB | None,
    bg: str | int | RGB | None,
    bold: bool | None,
    dim: bool | None,
    underline: bool | None,
    overline: bool | None,
    italic: bool | None,
    blink: bool | None,
    reverse: bool | None,
    strikethrough: bool | None,
) -> str:
    prefix = _paint(fg, False) if fg is not None else ""
    if bg is not None:
        prefix += _paint(bg, True)
    for flag, on, off in (
        (bold, 1, 22),
        (dim, 2, 22),
        (underline, 4, 24),
        (overline, 53, 55),
        (italic, 3, 23),
        (blink, 5, 25),
        (reverse, 7, 27),
        (strikethrough, 9, 29),
    ):
        if flag is not None:
            prefix += sgr(on if flag else off)
    return prefix
