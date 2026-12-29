import sys
from collections.abc import Iterable, Mapping
from typing import Self, TypeVar

from .style_builder import RgbTuple
from .types import Attribute, Color, ColorMode

_T = TypeVar("_T")
_S = TypeVar("_S", bound="StyleBase")

if sys.platform == "win32":
    def enable_windows_vt(stream: object) -> bool | None: ...

class StyleBase:
    fg: Color | None
    bg: Color | None
    attrs: frozenset[Attribute]
    mode: ColorMode
    next_color_for_bg: bool
    only_visible_if_colors_enabled: bool
    @property
    def extensions(self) -> Mapping[str, str | RgbTuple | Self]: ...
    url: str | None
    def _initialize(
        self,
        fg: Color | None,
        bg: Color | None,
        attrs: frozenset[Attribute],
        next_bg: bool,
        mode: ColorMode,
        visible: bool,
        extensions: dict[str, str | RgbTuple | Self] | None,
        url: str | None,
    ) -> None: ...
    def rgb(
        self, color: int | str | RgbTuple, g: int | None = None, b: int | None = None
    ) -> Self: ...
    def color256(self, index: int) -> Self: ...
    def _with_color(self, value: Color) -> Self: ...
    def _render_text(self, text: str, mode: ColorMode | None = None) -> str: ...
    def _replace(self, **changes: object) -> Self: ...
    def __call__(
        self, *args: object, sep: str = " ", mode: ColorMode | None = None
    ) -> str: ...

class Transition:
    @staticmethod
    def color(value: Color) -> Transition: ...
    @staticmethod
    def attribute(value: Attribute) -> Transition: ...
    @staticmethod
    def background() -> Transition: ...
    @staticmethod
    def visible() -> Transition: ...
    def __get__(self, obj: _S, owner: type[_S]) -> _S: ...

def builder_type(base: type[_T]) -> type[_T]: ...
def palette(r: int, g: int, b: int) -> int: ...
def ansi16(code: int, eps: float = ...) -> int: ...
def named_colors() -> dict[str, RgbTuple]: ...
def rgb_to_ansi_16(r: int, g: int, b: int) -> int: ...
def strip_ansi(text: str) -> str: ...

class Ansi16Code:
    def __init__(self, start: int, end: int) -> None: ...
    @property
    def start(self) -> int: ...
    @property
    def end(self) -> int: ...

class Extended256:
    def __init__(self, index: int) -> None: ...
    @property
    def index(self) -> int: ...

class Rgb:
    def __init__(self, r: int, g: int, b: int) -> None: ...
    @property
    def r(self) -> int: ...
    @property
    def g(self) -> int: ...
    @property
    def b(self) -> int: ...

def stylize(
    text: str,
    mode: int,
    fg: Color | None,
    bg: Color | None,
    attrs: Iterable[Attribute],
    visible: bool,
    url: str | None,
) -> str: ...
def color_codes(value: Color, background: bool, depth: int) -> tuple[str, str]: ...
def rgb_from_hex_or_named_color(color: str) -> Rgb: ...
def click_style(
    text: object,
    fg: str | int | RgbTuple | None = None,
    bg: str | int | RgbTuple | None = None,
    bold: bool | None = None,
    dim: bool | None = None,
    underline: bool | None = None,
    overline: bool | None = None,
    italic: bool | None = None,
    blink: bool | None = None,
    reverse: bool | None = None,
    strikethrough: bool | None = None,
    reset: bool = True,
) -> str: ...
def term_style(
    text: object,
    color: str | RgbTuple | None,
    on_color: str | RgbTuple | None,
    attrs: Iterable[str] | None,
) -> str: ...
def sgr(code: int) -> str: ...
def blessed_prefix(name: str) -> str: ...
def blessed_text(prefix: str, text: str) -> str: ...
def rich_text(body: str, style: str, no_color: bool) -> str: ...

class Chalk:
    def __init__(self, depth: int) -> None: ...
    def __call__(
        self, *args: object, sep: str = " ", mode: ColorMode | None = None
    ) -> str: ...
    def style(self, code: tuple[str, str] | tuple[int, int]) -> Chalk: ...
    def rgb(self, r: int, g: int, b: int) -> Chalk: ...
    def bg_rgb(self, r: int, g: int, b: int) -> Chalk: ...
    def hex(self, hex: str) -> Chalk: ...
    def bg_hex(self, hex: str) -> Chalk: ...
    bg_black: Chalk
    bg_black_bright: Chalk
    bg_blue: Chalk
    bg_blue_bright: Chalk
    bg_cyan: Chalk
    bg_cyan_bright: Chalk
    bg_gray: Chalk
    bg_green: Chalk
    bg_green_bright: Chalk
    bg_grey: Chalk
    bg_magenta: Chalk
    bg_magenta_bright: Chalk
    bg_red: Chalk
    bg_red_bright: Chalk
    bg_white: Chalk
    bg_white_bright: Chalk
    bg_yellow: Chalk
    bg_yellow_bright: Chalk
    black: Chalk
    black_bright: Chalk
    blue: Chalk
    blue_bright: Chalk
    bold: Chalk
    cyan: Chalk
    cyan_bright: Chalk
    dim: Chalk
    gray: Chalk
    green: Chalk
    green_bright: Chalk
    grey: Chalk
    hidden: Chalk
    inverse: Chalk
    italic: Chalk
    magenta: Chalk
    magenta_bright: Chalk
    overline: Chalk
    red: Chalk
    red_bright: Chalk
    reset: Chalk
    strikethrough: Chalk
    underline: Chalk
    visible: Chalk
    white: Chalk
    white_bright: Chalk
    yellow: Chalk
    yellow_bright: Chalk
