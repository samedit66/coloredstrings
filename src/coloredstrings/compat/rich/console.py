"""Plain text and simple Rich style strings. No markup or layout engine."""

import os
import sys
from typing import TextIO

from .._ansi import color, combine

_ATTRS = dict(
    bold="1",
    dim="2",
    italic="3",
    underline="4",
    blink="5",
    reverse="7",
    conceal="8",
    strike="9",
)


def _paint(name: str, background: bool) -> str:
    if name.startswith("#") and len(name) == 7:
        r, g, b = bytes.fromhex(name[1:])
        return color((r, g, b), background)
    return color(name, background)


def _render(body: str, style: str) -> str:
    front, _, back = style.partition(" on ")
    words = front.split()
    codes = [v for k, v in _ATTRS.items() if k in words]
    names = [word for word in words if word not in _ATTRS]
    if names:
        codes.append(_paint(names[-1], False))
    if back:
        codes.append(_paint(back, True))
    if not codes or not body:
        return body
    if "\n" in body:
        return "\n".join(
            combine(line, codes) if line else "" for line in body.split("\n")
        )
    return combine(body, codes)


class Console:
    def __init__(
        self,
        *,
        file: TextIO | None = None,
        force_terminal: bool | None = None,
        color_system: str | None = "auto",
        no_color: bool | None = None,
    ) -> None:
        if color_system not in (None, "auto", "standard", "truecolor"):
            raise NotImplementedError("Color conversion is not supported")
        self._file = file
        self._force = True if color_system not in (None, "auto") else force_terminal
        self._plain = color_system is None
        self._no_color = bool(os.getenv("NO_COLOR")) if no_color is None else no_color

    def print(
        self, *objects: str, sep: str = " ", end: str = "\n", style: str | None = None
    ) -> None:
        file = self._file if self._file is not None else sys.stdout
        enabled = (
            (file.isatty() or bool(os.getenv("FORCE_COLOR")))
            if self._force is None
            else self._force
        )
        body = sep.join(objects).replace("\r", "")
        if enabled and not self._plain and style:
            if self._no_color:
                style = " ".join(w for w in style.split() if w in _ATTRS)
            body = _render(body, style)
        file.write(body + end)
