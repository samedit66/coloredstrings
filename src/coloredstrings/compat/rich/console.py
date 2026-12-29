"""Plain text and simple Rich style strings. No markup or layout engine."""

import os
import sys
from typing import TextIO

from ..._native import rich_text as _render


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
            body = _render(body, style, self._no_color)
        file.write(body + end)
