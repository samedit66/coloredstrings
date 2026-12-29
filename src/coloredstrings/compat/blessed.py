"""Small xterm-style subset of Blessed's formatting strings."""

import os
import sys
from typing import TextIO

from ._ansi import BG, FG, sgr

_ATTRS = dict(bold="1", dim="2", italic="3", underline="4", blink="5", reverse="7")


class _Format(str):
    def __call__(self, *parts: str) -> str:
        body = "".join(parts)
        return (
            self + body.replace("\033[m", "\033[m" + self) + "\033[m" if self else body
        )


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
        fg, sep, bg = name.partition("_on_")
        if name.startswith("on_"):
            fg, sep, bg = "", "on_", name[3:]
        codes = []
        while fg:
            if fg in FG:
                codes.append(sgr(FG[fg]))
                break
            key, _, fg = fg.partition("_")
            if key not in _ATTRS:
                raise AttributeError(name)
            codes.append(sgr(_ATTRS[key]))
        if sep:
            if bg not in BG:
                raise AttributeError(name)
            codes.append(sgr(BG[bg]))
        value = _Format("".join(codes) if self.normal else "")
        setattr(self, name, value)
        return value
