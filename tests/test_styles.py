"""
The tests below are a direct port of the tests found in https://github.com/bluenote10/yachalk/blob/master/tests/test_chalk.py.
"""

from typing import Self

import pytest

from coloredstrings import ColorMode, StyleBuilder


@pytest.fixture
def style() -> StyleBuilder:
    return StyleBuilder(mode=ColorMode.ANSI_16)


def test_empty_str(style: StyleBuilder) -> None:
    assert style.red("") == ""


def test_aliases_follow_subclass_overrides() -> None:
    class CustomStyle(StyleBuilder):
        @property
        def dim(self) -> "CustomStyle":
            return self.bold

    custom = CustomStyle(mode=ColorMode.ANSI_16)
    assert custom.faint is custom.dark is custom.bold


@pytest.mark.parametrize(
    ("alias", "target"),
    [
        ("gray", "bright_black"),
        ("grey", "bright_black"),
        ("faint", "dim"),
        ("dark", "dim"),
        ("slow_blink", "blink"),
        ("reverse", "inverse"),
        ("concealed", "hidden"),
        ("strikethrough", "strike"),
        ("circle", "encircle"),
    ],
)
def test_aliases_share_transitions_and_follow_replacements(
    alias: str, target: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    class CustomStyle(StyleBuilder):
        pass

    style = CustomStyle(mode=ColorMode.ANSI_16).red
    assert getattr(style, alias) is getattr(style, target)
    with pytest.raises(AttributeError):
        setattr(style, alias, style.bold)

    monkeypatch.setattr(CustomStyle, target, property(lambda self: self.bold))
    assert getattr(style, alias) is style.bold
    base = StyleBuilder(mode=ColorMode.ANSI_16)
    assert getattr(base, alias) is getattr(base, target)


def test_aliases_follow_multiple_inheritance() -> None:
    class AlternateDim(StyleBuilder):
        @property
        def dim(self) -> Self:
            return self.italic

    class First(StyleBuilder):
        pass

    class Combined(First, AlternateDim):
        pass

    style = Combined(mode=ColorMode.ANSI_16).red
    assert style.faint is style.dark is style.italic


def test_aliases_respect_getattribute() -> None:
    class CustomStyle(StyleBuilder):
        def __getattribute__(self, name: str) -> object:
            return super().__getattribute__("blue" if name == "bright_black" else name)

    style = CustomStyle(mode=ColorMode.ANSI_16).on
    assert style.gray is style.grey is style.blue


def test_visible(style: StyleBuilder) -> None:
    # When visible and some colors are enabled, return just the text
    assert style.visible("foo", mode=ColorMode.ANSI_16) == "foo"
    assert style.red.visible("foo", mode=ColorMode.ANSI_16) == "\x1b[31mfoo\x1b[39m"

    # When no colors are enabled and the text is marked as visible, nothing is returned
    no_colors = style.color_mode(mode=ColorMode.NO_COLOR)
    assert no_colors.visible("foo") == ""
    assert no_colors.red.visible("foo") == ""


def test_reset(style: StyleBuilder) -> None:
    assert style.reset() == "\x1b[0m"


def test_basics(style: StyleBuilder) -> None:
    # attributes (ANSI 16 mode for deterministic codes)
    assert style.bold("foo", mode=ColorMode.ANSI_16) == "\x1b[1mfoo\x1b[22m"
    assert style.dim("foo", mode=ColorMode.ANSI_16) == "\x1b[2mfoo\x1b[22m"
    assert style.italic("foo", mode=ColorMode.ANSI_16) == "\x1b[3mfoo\x1b[23m"
    assert style.underline("foo", mode=ColorMode.ANSI_16) == "\x1b[4mfoo\x1b[24m"
    assert style.overline("foo", mode=ColorMode.ANSI_16) == "\x1b[53mfoo\x1b[55m"
    assert style.hidden("foo", mode=ColorMode.ANSI_16) == "\x1b[8mfoo\x1b[28m"
    assert style.strike("foo", mode=ColorMode.ANSI_16) == "\x1b[9mfoo\x1b[29m"

    # 16-color foregrounds
    assert style.black("foo", mode=ColorMode.ANSI_16) == "\x1b[30mfoo\x1b[39m"
    assert style.red("foo", mode=ColorMode.ANSI_16) == "\x1b[31mfoo\x1b[39m"
    assert style.green("foo", mode=ColorMode.ANSI_16) == "\x1b[32mfoo\x1b[39m"
    assert style.yellow("foo", mode=ColorMode.ANSI_16) == "\x1b[33mfoo\x1b[39m"
    assert style.blue("foo", mode=ColorMode.ANSI_16) == "\x1b[34mfoo\x1b[39m"
    assert style.magenta("foo", mode=ColorMode.ANSI_16) == "\x1b[35mfoo\x1b[39m"
    assert style.cyan("foo", mode=ColorMode.ANSI_16) == "\x1b[36mfoo\x1b[39m"
    assert style.white("foo", mode=ColorMode.ANSI_16) == "\x1b[37mfoo\x1b[39m"

    # bright names
    assert style.bright_black("foo", mode=ColorMode.ANSI_16) == "\x1b[90mfoo\x1b[39m"
    assert style.bright_red("foo", mode=ColorMode.ANSI_16) == "\x1b[91mfoo\x1b[39m"
    assert style.bright_green("foo", mode=ColorMode.ANSI_16) == "\x1b[92mfoo\x1b[39m"
    assert style.bright_yellow("foo", mode=ColorMode.ANSI_16) == "\x1b[93mfoo\x1b[39m"
    assert style.bright_blue("foo", mode=ColorMode.ANSI_16) == "\x1b[94mfoo\x1b[39m"
    assert style.bright_magenta("foo", mode=ColorMode.ANSI_16) == "\x1b[95mfoo\x1b[39m"
    assert style.bright_cyan("foo", mode=ColorMode.ANSI_16) == "\x1b[96mfoo\x1b[39m"
    assert style.bright_white("foo", mode=ColorMode.ANSI_16) == "\x1b[97mfoo\x1b[39m"

    # gray/grey aliases map to bright_black
    assert style.gray("foo", mode=ColorMode.ANSI_16) == "\x1b[90mfoo\x1b[39m"
    assert style.grey("foo", mode=ColorMode.ANSI_16) == "\x1b[90mfoo\x1b[39m"

    # backgrounds via .on
    assert style.on.black("foo", mode=ColorMode.ANSI_16) == "\x1b[40mfoo\x1b[49m"
    assert style.on.red("foo", mode=ColorMode.ANSI_16) == "\x1b[41mfoo\x1b[49m"
    assert style.on.green("foo", mode=ColorMode.ANSI_16) == "\x1b[42mfoo\x1b[49m"
    assert style.on.yellow("foo", mode=ColorMode.ANSI_16) == "\x1b[43mfoo\x1b[49m"
    assert style.on.blue("foo", mode=ColorMode.ANSI_16) == "\x1b[44mfoo\x1b[49m"
    assert style.on.magenta("foo", mode=ColorMode.ANSI_16) == "\x1b[45mfoo\x1b[49m"
    assert style.on.cyan("foo", mode=ColorMode.ANSI_16) == "\x1b[46mfoo\x1b[49m"
    assert style.on.white("foo", mode=ColorMode.ANSI_16) == "\x1b[47mfoo\x1b[49m"

    assert (
        style.on.bright_black("foo", mode=ColorMode.ANSI_16) == "\x1b[100mfoo\x1b[49m"
    )
    assert style.on.bright_red("foo", mode=ColorMode.ANSI_16) == "\x1b[101mfoo\x1b[49m"
    assert (
        style.on.bright_green("foo", mode=ColorMode.ANSI_16) == "\x1b[102mfoo\x1b[49m"
    )
    assert (
        style.on.bright_yellow("foo", mode=ColorMode.ANSI_16) == "\x1b[103mfoo\x1b[49m"
    )
    assert style.on.bright_blue("foo", mode=ColorMode.ANSI_16) == "\x1b[104mfoo\x1b[49m"
    assert (
        style.on.bright_magenta("foo", mode=ColorMode.ANSI_16) == "\x1b[105mfoo\x1b[49m"
    )
    assert style.on.bright_cyan("foo", mode=ColorMode.ANSI_16) == "\x1b[106mfoo\x1b[49m"
    assert (
        style.on.bright_white("foo", mode=ColorMode.ANSI_16) == "\x1b[107mfoo\x1b[49m"
    )

    assert style.on.gray("foo", mode=ColorMode.ANSI_16) == "\x1b[100mfoo\x1b[49m"
    assert style.on.grey("foo", mode=ColorMode.ANSI_16) == "\x1b[100mfoo\x1b[49m"


@pytest.mark.parametrize(
    ("mode", "foreground", "background"),
    [
        (
            ColorMode.TRUE_COLOR,
            "\x1b[38;2;20;40;60mfoo\x1b[39m",
            "\x1b[48;2;20;40;60mfoo\x1b[49m",
        ),
        (
            ColorMode.EXTENDED_256,
            "\x1b[38;5;23mfoo\x1b[39m",
            "\x1b[48;5;23mfoo\x1b[49m",
        ),
        (ColorMode.ANSI_16, "\x1b[30mfoo\x1b[39m", "\x1b[40mfoo\x1b[49m"),
        (ColorMode.NO_COLOR, "foo", "foo"),
    ],
)
def test_rgb_hex(mode: ColorMode, foreground: str, background: str) -> None:
    style = StyleBuilder(mode=mode)
    for base, expected in ((style, foreground), (style.on, background)):
        assert base.rgb(20, 40, 60)("foo", mode=mode) == expected
        assert base.rgb("14283c")("foo", mode=mode) == expected
        with pytest.warns(DeprecationWarning, match="Use .rgb. instead"):
            legacy = base.hex("14283c")
        assert legacy("foo", mode=mode) == expected


def test_palette_completions_are_callable() -> None:
    import coloredstrings as cs
    from coloredstrings.utils import _NAMED_COLORS

    for name in _NAMED_COLORS:
        assert isinstance(getattr(cs, name), StyleBuilder)
        assert isinstance(getattr(cs.bold.on, name), StyleBuilder)


def test_disabled_mode() -> None:
    style = StyleBuilder(mode=ColorMode.NO_COLOR)
    assert style.black("foo") == "foo"


def test_type_support(style: StyleBuilder) -> None:
    class Custom:
        def __str__(self) -> str:
            return "custom"

    assert style.black(42, mode=ColorMode.ANSI_16) == "\x1b[30m42\x1b[39m"
    assert style.black(1.0, mode=ColorMode.ANSI_16) == "\x1b[30m1.0\x1b[39m"
    assert style.black(True, mode=ColorMode.ANSI_16) == "\x1b[30mTrue\x1b[39m"
    assert style.black(Custom(), mode=ColorMode.ANSI_16) == "\x1b[30mcustom\x1b[39m"


def test_vararg_support(style: StyleBuilder) -> None:
    assert style.black("a", "b", "c", mode=ColorMode.ANSI_16) == "\x1b[30ma b c\x1b[39m"
    assert (
        style.black("a", "b", "c", sep="", mode=ColorMode.ANSI_16)
        == "\x1b[30mabc\x1b[39m"
    )
    assert style.black(1, 2, 3, mode=ColorMode.ANSI_16) == "\x1b[30m1 2 3\x1b[39m"
    assert (
        style.black(1, 2, 3, sep=", ", mode=ColorMode.ANSI_16)
        == "\x1b[30m1, 2, 3\x1b[39m"
    )


def test_extend_style(style: StyleBuilder) -> None:
    style = style.color_mode(ColorMode.ANSI_16).extend(
        primary="blue",
        secondary=(169, 169, 169),
        success=style.green,
    )

    assert style.primary("foo") == "\x1b[94mfoo\x1b[39m"
    # rgb gray (169,169,169) should map to ANSI white (37) in ANSI_16 mode
    assert style.secondary("foo") == "\x1b[37mfoo\x1b[39m"
    assert style.success("foo") == "\x1b[32mfoo\x1b[39m"


def test_support_nesting_styles_of_same_type(style: StyleBuilder) -> None:
    # Use ANSI 16 for deterministic SGR codes
    s = style.red(
        " a "
        + StyleBuilder().yellow(
            " b " + StyleBuilder().green(" c ", mode=ColorMode.ANSI_16) + " b ",
            mode=ColorMode.ANSI_16,
        )
        + " a ",
        mode=ColorMode.ANSI_16,
    )
    assert (
        s
        == "\x1b[31m a \x1b[33m b \x1b[32m c \x1b[39m\x1b[31m\x1b[33m b \x1b[39m\x1b[31m a \x1b[39m"
    )


def test_line_breaks_should_close_and_open_colors(style: StyleBuilder) -> None:
    assert (
        style.grey("hello\nworld", mode=ColorMode.ANSI_16)
        == "\u001b[90mhello\u001b[39m\n\u001b[90mworld\u001b[39m"
    )


def test_line_breaks_should_close_and_open_colors_with_crlf(
    style: StyleBuilder,
) -> None:
    assert (
        style.grey("hello\r\nworld", mode=ColorMode.ANSI_16)
        == "\u001b[90mhello\u001b[39m\r\n\u001b[90mworld\u001b[39m"
    )


def test_line_breaks_should_close_and_open_colors_multiple_occurrences(
    style: StyleBuilder,
) -> None:
    assert (
        style.grey(" a \r\n b \n c \r\n d ", mode=ColorMode.ANSI_16)
        == "\u001b[90m a \u001b[39m\r\n\u001b[90m b \u001b[39m\n\u001b[90m c \u001b[39m\r\n\u001b[90m d \u001b[39m"
    )


def test_reset_in_disabled_mode(style: StyleBuilder) -> None:
    plain = style.color_mode(ColorMode.NO_COLOR)
    assert plain.reset() == ""
    assert plain.red.reset("message") == "message"
    assert plain.reset.visible("message") == ""


def test_reset_preserves_nested_codes(style: StyleBuilder) -> None:
    text = style.red("message")
    assert style.reset(text) == "\x1b[0m" + text
    assert style.reset.red("x") == "\x1b[0m\x1b[31mx\x1b[39m"


def test_registered_styles_compose_in_the_callers_mode(style: StyleBuilder) -> None:
    theme = style.extend(success=style.green, notice=style.red.bold.on.white)
    assert theme.bold.success("x") == style.bold.green("x")
    assert theme.on.success("x") == style.on.green("x")
    assert theme.blue.notice("x") == style.red.bold.on.white("x")
    assert theme.color_mode(ColorMode.NO_COLOR).notice("x") == "x"
    assert theme.success.notice("x") == theme.notice("x")


def test_registered_styles_merge_metadata_and_extension_precedence(
    style: StyleBuilder,
) -> None:
    extension = (
        style.color_mode(ColorMode.TRUE_COLOR)
        .red.bold.visible.link("https://example.com")
        .extend(shared="coral", nested="blue")
    )
    theme = style.green.underline.extend(shared="lime", accent=extension)
    merged = theme.accent
    expected = style.red.bold.underline.visible.link("https://example.com")

    assert merged.mode == style.mode
    assert merged.attrs == expected.attrs
    # Independent attributes have no promised byte order; compare the same ordering.
    expected = StyleBuilder(
        fg=expected.fg,
        attrs=merged.attrs,
        mode=style.mode,
        url=expected.url,
        only_visible_if_colors_enabled=True,
    )
    assert merged("x") == expected("x")
    assert merged.shared("x") == expected.rgb("lime")("x")
    assert merged.nested("x") == expected.rgb("blue")("x")


def test_unknown_attribute_uses_python_lookup(style: StyleBuilder) -> None:
    import coloredstrings as cs

    for target in (cs, style):
        assert not hasattr(target, "missing_style")
        assert getattr(target, "missing_style", None) is None
    with pytest.raises(ValueError):
        style.rgb("missing_style")


@pytest.mark.parametrize("mode", list(ColorMode))
def test_color_bounds_are_checked_when_style_is_created(mode):
    style = StyleBuilder(mode=mode)
    assert style.rgb(0, 255, 0)("x") == style.rgb("#00ff00")("x")
    assert style.on.rgb((255, 0, 255))("x") == style.on.rgb("#ff00ff")("x")
    for invalid in (-1, 256):
        with pytest.raises(ValueError, match="0.*255"):
            style.color256(invalid)
        with pytest.raises(ValueError, match="0.*255"):
            style.on.rgb(invalid, 0, 0)
        with pytest.raises(ValueError, match="0.*255"):
            style.rgb((0, invalid, 0))
        with pytest.raises(ValueError, match="0.*255"):
            style.extend(accent=(0, 0, invalid)).accent


@pytest.mark.parametrize("value", [1.5, "7", True, None])
def test_color_channels_and_palette_indices_require_integers(style, value):
    with pytest.raises(TypeError):
        style.color256(value)
    with pytest.raises(TypeError):
        style.rgb((0, 0, value))


@pytest.mark.parametrize("color", [(), (12, 34), (12, 34, 56, 78)])
def test_rgb_tuple_requires_three_components(style, color):
    with pytest.raises(ValueError, match="three"):
        style.rgb(color)


def test_palette_endpoints_are_valid():
    style = StyleBuilder(mode=ColorMode.EXTENDED_256)
    assert style.on.color256(0)("x") == "\x1b[48;5;0mx\x1b[49m"
    assert style.color256(255)("x") == "\x1b[38;5;255mx\x1b[39m"


def test_reused_style_keeps_overrides_local(style: StyleBuilder) -> None:
    rgb = style.color_mode(ColorMode.TRUE_COLOR).rgb(1, 2, 3).bold
    expected = "\x1b[38;2;1;2;3m\x1b[1mx\x1b[22m\x1b[39m"
    assert rgb("x") == expected
    assert rgb("x", mode=ColorMode.NO_COLOR) == "x"
    assert rgb("x", mode=ColorMode.ANSI_16) == style.rgb(1, 2, 3).bold("x")
    assert rgb("x") == expected
    assert rgb.color_mode(ColorMode.NO_COLOR)("x") == "x"


def test_repeated_chains_keep_themes_and_links_separate(style: StyleBuilder) -> None:
    a = style.extend(status="red")
    b = style.extend(status="blue")
    for theme, color in [(a, "red"), (b, "blue"), (a, "red")]:
        assert theme.bold.status("x") == style.bold.rgb(color)("x")
        link = theme.red.link(color).bold
        assert f"\x1b]8;;{color}\x1b\\" in link("x")
        assert link("x") == style.red.bold.link(color)("x")


def test_reused_style_restores_nested_codes_and_crlf(style: StyleBuilder) -> None:
    red = style.red
    assert red("plain") == "\x1b[31mplain\x1b[39m"
    assert red("a\x1b[39mb\r\nc\x1b[0md") == (
        "\x1b[31ma\x1b[39m\x1b[31mb\x1b[39m\r\n\x1b[31mc\x1b[0m\x1b[31md\x1b[39m"
    )
    assert red("") == ""
    assert red(0, False, sep=":") == "\x1b[31m0:False\x1b[39m"
