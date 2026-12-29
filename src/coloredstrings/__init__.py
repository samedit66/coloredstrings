from __future__ import annotations

from .color_support import ColorMode
from .color_support import detect_color_support as _detect_color_support

# Capture the terminal mode at import. Materialize styles on first use.
_DEFAULT_MODE = _detect_color_support()

__all__ = [
    "ColorMode",
    "StyleBuilder",
    "black",
    "blink",
    "blue",
    "bold",
    "bright_black",
    "bright_blue",
    "bright_cyan",
    "bright_green",
    "bright_magenta",
    "bright_red",
    "bright_white",
    "bright_yellow",
    "circle",
    "color256",
    "color_mode",
    "concealed",
    "cyan",
    "dark",
    "dim",
    "double_underline",
    "encircle",
    "extend",
    "faint",
    "framed",
    "gray",
    "green",
    "grey",
    "hidden",
    "inverse",
    "italic",
    "link",
    "magenta",
    "on",
    "overline",
    "rapid_blink",
    "red",
    "reset",
    "reverse",
    "rgb",
    "slow_blink",
    "strike",
    "strikethrough",
    "strip_ansi",
    "style",
    "underline",
    "visible",
    "white",
    "yellow",
]


def _publish_defaults() -> None:
    from .color_support import _prepare_output
    from .style_builder import StyleBuilder

    base = StyleBuilder(mode=_prepare_output(_DEFAULT_MODE))
    exports = {
        name: getattr(base, name)
        for name in __all__
        if name not in ("ColorMode", "StyleBuilder", "style", "strip_ansi", "rgb")
    }
    globals().update(exports, StyleBuilder=StyleBuilder, style=base)


def __getattr__(name: str) -> object:
    if name in {"types", "utils", "stylize", "style_builder", "ansi_conversions"}:
        from importlib import import_module

        return import_module(f".{name}", __name__)
    if name == "strip_ansi":
        from .utils import strip_ansi

        globals()[name] = strip_ansi
        return strip_ansi
    if name.startswith("_"):
        raise AttributeError(name)
    if "style" not in globals():
        _publish_defaults()
    if name == "rgb":
        globals()[name] = globals()["style"].rgb
    if name in __all__:
        return globals()[name]
    return globals()["style"].__getattr__(name)


def __dir__() -> list[str]:
    return __all__


if "style" in globals():
    globals().pop("rgb", None)
    _publish_defaults()
