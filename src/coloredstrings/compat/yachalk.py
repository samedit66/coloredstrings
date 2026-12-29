"""Independent mode selection for yachalk-style chains."""

import os
from enum import Enum
from typing import Final

from .._native import Chalk
from ..color_support import detect_color_support


class ColorMode(Enum):
    AllOff = 0
    Basic16 = 1
    Extended256 = 2
    FullTrueColor = 3


class _Style:
    """Cache only requested styles on the factory until the next mode change."""

    def __set_name__(self, owner: type["ChalkFactory"], name: str) -> None:
        self.name = name

    def __get__(self, factory: "ChalkFactory", owner: type["ChalkFactory"]) -> Chalk:
        style = getattr(factory._root, self.name)
        assert isinstance(style, Chalk)
        setattr(factory, self.name, style)
        factory._cached.add(self.name)
        return style


class ChalkFactory:
    """Changing the factory mode leaves previously captured styles intact."""

    def __init__(self, mode: ColorMode = ColorMode.FullTrueColor) -> None:
        self._cached: set[str] = set()
        self.set_color_mode(mode)

    def set_color_mode(self, mode: ColorMode) -> None:
        self._mode = mode
        for name in self._cached:
            vars(self).pop(name, None)
        self._cached.clear()
        self._root = Chalk(mode.value)

    bg_black: _Style = _Style()
    bg_black_bright: _Style = _Style()
    bg_blue: _Style = _Style()
    bg_blue_bright: _Style = _Style()
    bg_cyan: _Style = _Style()
    bg_cyan_bright: _Style = _Style()
    bg_gray: _Style = _Style()
    bg_green: _Style = _Style()
    bg_green_bright: _Style = _Style()
    bg_grey: _Style = _Style()
    bg_magenta: _Style = _Style()
    bg_magenta_bright: _Style = _Style()
    bg_red: _Style = _Style()
    bg_red_bright: _Style = _Style()
    bg_white: _Style = _Style()
    bg_white_bright: _Style = _Style()
    bg_yellow: _Style = _Style()
    bg_yellow_bright: _Style = _Style()
    black: _Style = _Style()
    black_bright: _Style = _Style()
    blue: _Style = _Style()
    blue_bright: _Style = _Style()
    bold: _Style = _Style()
    cyan: _Style = _Style()
    cyan_bright: _Style = _Style()
    dim: _Style = _Style()
    gray: _Style = _Style()
    green: _Style = _Style()
    green_bright: _Style = _Style()
    grey: _Style = _Style()
    hidden: _Style = _Style()
    inverse: _Style = _Style()
    italic: _Style = _Style()
    magenta: _Style = _Style()
    magenta_bright: _Style = _Style()
    overline: _Style = _Style()
    red: _Style = _Style()
    red_bright: _Style = _Style()
    reset: _Style = _Style()
    strikethrough: _Style = _Style()
    underline: _Style = _Style()
    visible: _Style = _Style()
    white: _Style = _Style()
    white_bright: _Style = _Style()
    yellow: _Style = _Style()
    yellow_bright: _Style = _Style()

    def style(self, code: tuple[str, str] | tuple[int, int]) -> Chalk:
        return self._root.style(code)

    def rgb(self, r: int, g: int, b: int) -> Chalk:
        return self._root.rgb(r, g, b)

    def bg_rgb(self, r: int, g: int, b: int) -> Chalk:
        return self._root.bg_rgb(r, g, b)

    def hex(self, hex: str) -> Chalk:
        return self._root.hex(hex)

    def bg_hex(self, hex: str) -> Chalk:
        return self._root.bg_hex(hex)

    def get_color_mode(self) -> ColorMode:
        return self._mode

    def disable_all_ansi(self) -> None:
        self.set_color_mode(ColorMode.AllOff)

    def enable_basic_colors(self) -> None:
        self.set_color_mode(ColorMode.Basic16)

    def enable_extended_colors(self) -> None:
        self.set_color_mode(ColorMode.Extended256)

    def enable_full_colors(self) -> None:
        self.set_color_mode(ColorMode.FullTrueColor)


def create_chalk() -> ChalkFactory:
    force = os.getenv("FORCE_COLOR")
    if force is not None:
        if force.lower() in ("", "true"):
            return ChalkFactory(ColorMode.Basic16)
        if force.lower() == "false":
            return ChalkFactory(ColorMode.AllOff)
        try:
            return ChalkFactory(ColorMode(int(force)))
        except ValueError:
            pass
    return ChalkFactory(ColorMode(int(detect_color_support())))


chalk: Final = create_chalk()
