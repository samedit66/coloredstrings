from __future__ import annotations

import os

from ._checking import TYPE_CHECKING
from ._mode import ColorMode
from .color_support import detect_color_support as _detect_color_support

# Preserve import-time terminal and backend selection. Load the dataclasses
# and native renderer only when a caller first asks for a style.
_DEFAULT_MODE = _detect_color_support()
_PURE_PYTHON = os.environ.get("COLOREDSTRINGS_PURE_PYTHON") == "1"

if TYPE_CHECKING:
    from ._defaults import (
        StyleBuilder,
        black,
        blink,
        blue,
        bold,
        bright_black,
        bright_blue,
        bright_cyan,
        bright_green,
        bright_magenta,
        bright_red,
        bright_white,
        bright_yellow,
        circle,
        color256,
        color_mode,
        concealed,
        cyan,
        dark,
        dim,
        double_underline,
        encircle,
        extend,
        faint,
        framed,
        gray,
        green,
        grey,
        hidden,
        inverse,
        italic,
        link,
        magenta,
        on,
        overline,
        rapid_blink,
        red,
        reset,
        reverse,
        slow_blink,
        strike,
        strikethrough,
        style,
        underline,
        visible,
        white,
        yellow,
    )
    from .utils import strip_ansi

    rgb = style.rgb

    def __getattr__(name: str) -> StyleBuilder: ...
else:

    def _publish_defaults() -> dict[str, object]:
        from . import _defaults

        exports: dict[str, object] = {
            key: vars(_defaults)[key]
            for key in __all__
            if key not in ("ColorMode", "strip_ansi", "rgb")
        }
        globals().update(exports)
        return exports

    def __getattr__(name: str) -> object:
        if name in {"types", "utils", "stylize", "style_builder", "ansi_conversions"}:
            from importlib import import_module

            return import_module(f".{name}", __name__)
        if name == "rgb":
            from . import _defaults

            rgb = _defaults.style.rgb
            globals()[name] = rgb
            return rgb
        if name == "strip_ansi":
            from .utils import strip_ansi

            globals()[name] = strip_ansi
            return strip_ansi
        if name.startswith("_"):
            raise AttributeError(name)
        if name in __all__ and name != "ColorMode":
            return _publish_defaults()[name]
        from . import _defaults

        return _defaults.style.__getattr__(name)


def __dir__() -> list[str]:
    return __all__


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


# reload() keeps module globals. Rebuild any already materialized styles
# against the newly detected terminal mode.
if not TYPE_CHECKING and "_defaults" in globals():
    from importlib import reload as _reload

    from . import _defaults

    _reload(_defaults)
    globals().pop("rgb", None)
    _publish_defaults()
