"""termcolor-style calls for ANSI terminals."""

import os
import sys
from collections.abc import Iterable
from typing import TextIO

from .._native import term_style as _render
from ..style_builder import RgbTuple as RGB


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
    return _render(text, color, on_color, attrs)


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
