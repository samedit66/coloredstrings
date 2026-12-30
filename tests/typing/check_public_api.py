import sys
from collections.abc import Mapping
from typing import assert_type

import coloredstrings as cs
from coloredstrings import StyleBuilder
from coloredstrings.style_builder import RgbTuple, StyleExtension


class CustomStyle(StyleBuilder):
    pass


def check_public_api() -> None:
    assert_type(CustomStyle().red.faint.on.gray.reverse, CustomStyle)
    style = StyleBuilder(mode=None, extensions=None)
    accent: RgbTuple = (255, 0, 0)
    theme: dict[str, StyleExtension] = {"accent": accent, "warning": style}
    assert_type(StyleBuilder.for_stream(sys.stderr).gray, StyleBuilder)
    assert_type(
        cs.color_mode(cs.ColorMode.TRUE_COLOR).link("https://example.org"), StyleBuilder
    )
    assert_type(cs.extend(theme).warning("a", "b", sep=""), str)
    colors: Mapping[str, str] = {"accent": "coral"}
    assert_type(style.extend(colors).accent.bold("ok"), str)
    assert_type(cs.coral.on.rebeccapurple.bold, StyleBuilder)
    assert_type(cs.extend(info="blue").on.info("a", 1, sep=""), str)
    assert_type(cs.red.rgb("aliceblue"), StyleBuilder)
    assert_type(style.rgb(255, 0, 0), StyleBuilder)
    assert_type(style.rgb((255, 0, 0)), StyleBuilder)
    assert_type(style.rgb("coral"), StyleBuilder)
    assert_type(style.rgb("coral", 1, 2), StyleBuilder)
    assert_type(style.strikethrough.bold, StyleBuilder)
    assert_type(cs.rgb(255, 0, 0), StyleBuilder)
    assert_type(cs.strikethrough.bold, StyleBuilder)
