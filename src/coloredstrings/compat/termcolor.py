"""termcolor-style calls for ANSI terminals."""

import os
import sys
from collections.abc import Iterable
from functools import lru_cache
from typing import TextIO

from ._ansi import FG, RESET, RGB, sgr
from ._ansi import color as _color

_ATTRS = dict(
    bold="1",
    dark="2",
    italic="3",
    underline="4",
    blink="5",
    reverse="7",
    concealed="8",
    strike="9",
)
_NAMES: dict[str, str] = {k.replace("bright_", "light_"): k for k in FG}
_NAMES.pop("light_black")
_NAMES.pop("light_white")
_NAMES.update(
    grey="black", light_grey="white", dark_grey="bright_black", white="bright_white"
)


def _enabled(no: bool | None, force: bool | None) -> bool:
    if no or force:
        return not no
    if os.getenv("ANSI_COLORS_DISABLED") or os.getenv("NO_COLOR"):
        return False
    return bool(os.getenv("FORCE_COLOR")) or (
        os.getenv("TERM") != "dumb" and bool(sys.stdout.isatty())
    )


def colored(
    text: object,
    color: str | RGB | None = None,
    on_color: str | RGB | None = None,
    attrs: Iterable[str] | None = None,
    *,
    no_color: bool | None = None,
    force_color: bool | None = None,
) -> str:
    if not _enabled(no_color, force_color):
        return str(text)
    prefix = _prefix(color, on_color, tuple(attrs) if attrs is not None else ())
    return prefix + str(text) + RESET


@lru_cache(maxsize=256)
def _prefix(
    color: str | RGB | None, on_color: str | RGB | None, attrs: tuple[str, ...]
) -> str:
    codes = [_ATTRS[a] for a in attrs]
    if color is not None:
        codes.append(_color(_NAMES[color] if isinstance(color, str) else color))
    if on_color is not None:
        if isinstance(on_color, str):
            if not on_color.startswith("on_"):
                raise KeyError(on_color)
            on_color = _NAMES[on_color[3:]]
        codes.append(_color(on_color, True))
    return sgr(";".join(codes)) if codes else ""


def cprint(
    text: object,
    color: str | RGB | None = None,
    on_color: str | RGB | None = None,
    attrs: Iterable[str] | None = None,
    *,
    no_color: bool | None = None,
    force_color: bool | None = None,
    file: TextIO | None = None,
    end: str = "\n",
    flush: bool = False,
    sep: str = " ",
) -> None:
    print(
        colored(
            text, color, on_color, attrs, no_color=no_color, force_color=force_color
        ),
        file=file,
        end=end,
        flush=flush,
        sep=sep,
    )
