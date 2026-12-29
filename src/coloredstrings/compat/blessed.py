"""Small xterm-style subset of Blessed's formatting strings."""

import os
import sys
from typing import TextIO

from .._native import blessed_prefix as _prefix
from .._native import blessed_text as _render


class _Format(str):
    def __call__(self, *parts: str) -> str:
        return _render(self, "".join(parts))


class Terminal:
    normal: str

    def __init__(
        self,
        kind: str | None = None,
        stream: TextIO | None = None,
        force_styling: bool | None = False,
    ) -> None:
        if kind not in (None, "xterm", "xterm-256color"):
            raise NotImplementedError("Only xterm formatting is supported")
        target = stream if stream is not None else sys.stdout
        enabled = (
            bool(os.getenv("FORCE_COLOR"))
            or force_styling is not None
            and (force_styling or target.isatty())
        )
        self.normal = "\033[m" if enabled and not os.getenv("NO_COLOR") else ""

    def __getattr__(self, name: str) -> _Format:
        if name.startswith("_"):
            raise AttributeError(name)
        prefix = _prefix(name)
        value = _Format(prefix if self.normal else "")
        setattr(self, name, value)
        return value
