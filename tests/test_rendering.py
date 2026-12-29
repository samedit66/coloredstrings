import pytest
from reference import render

from coloredstrings import ColorMode, StyleBuilder


@pytest.mark.parametrize("mode", list(ColorMode))
def test_rendering_matches_python(mode: ColorMode) -> None:
    base = StyleBuilder(mode=mode)
    for style in (
        base,
        base.reset.red.bold,
        base.visible,
        base.red.on.blue,
        base.link("https://example.org/путь"),
        base.rgb(3, 5, 8).underline,
        base.extend(warn=base.yellow.bold).warn,
    ):
        for text in (
            "",
            "ASCII",
            "\x00",
            "é",
            "Проверка 🙂",
            "\ud800",
            "\n",
            "\r\n\nend\r",
            "one\ntwo\r\nthree\n",
            "\udfff\n",
            "a\x1b[39mb\n\x1b[0mc",
        ):
            assert style(text) == render(style, text)
        assert style(0, False, sep=":") == render(style, 0, False, sep=":")
        assert style("x", mode=ColorMode.TRUE_COLOR) == render(
            style, "x", mode=ColorMode.TRUE_COLOR
        )


def test_repeated_calls_do_not_mutate_mode() -> None:
    style = StyleBuilder(mode=ColorMode.TRUE_COLOR).red.bold
    expected = style("x")
    assert style.color_mode(ColorMode.NO_COLOR)("x") == "x"
    assert style("x") == expected
    with pytest.raises(AttributeError):
        setattr(style, "mode", ColorMode.NO_COLOR)


def test_nested_reopens_in_order_without_python_rendering(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    base = StyleBuilder(mode=ColorMode.TRUE_COLOR)
    style = base.reset.red.on.blue.bold.dim.link("https://пример.рф/a")
    inputs = [
        base.green("inner") + base.on.yellow("bg"),
        "\x1b[22m\x1b[22m\x1b[39m\x1b[49m",
        "🙂\x1b[0m\r\n\x1b[22m\n\x1b[0m",
        base.link("https://example.com")("nested") + "\x1b[0m",
        "malformed\x1b[\x1b[1;0m\x1b[31m",
        "\udfff\x1b[0m\x00",
    ]
    expected = [render(style, text) for text in inputs]

    def fail(*args: object, **kwargs: object) -> str:
        raise AssertionError("nested ANSI rendering fell back to Python")

    monkeypatch.setattr(StyleBuilder, "_render_args", fail)
    for _ in range(2):
        assert [style(text) for text in inputs] == expected


def test_dynamic_colors_keep_context_and_validate_cached_values() -> None:
    base = StyleBuilder(mode=ColorMode.TRUE_COLOR)
    for _ in range(2):
        assert base.rgb(1, 2, 3)("x") == "\x1b[38;2;1;2;3mx\x1b[39m"
    with pytest.raises(TypeError):
        base.rgb(True, 2, 3)
    assert base.on.rgb(1, 2, 3)("x") == "\x1b[48;2;1;2;3mx\x1b[49m"
    assert base.color_mode(ColorMode.NO_COLOR).rgb(1, 2, 3)("x") == "x"
    assert base.color256(1)("x") == "\x1b[38;5;1mx\x1b[39m"
    with pytest.raises(TypeError):
        base.color256(True)


@pytest.mark.parametrize("unit", ["a", "é", "я", "🙂", "\udfff", "\0"])
@pytest.mark.parametrize("length", [1, 64, 65, 1024])
def test_unicode_storage_boundaries(unit: str, length: int) -> None:
    base = StyleBuilder(mode=ColorMode.TRUE_COLOR)
    text = unit * length
    for style in (base, base.red, base.link("https://example.org/📚")):
        result = style(text)
        expected = render(style, text)
        assert result == expected
        assert result.isascii() == expected.isascii()
        assert hash(result) == hash(expected)


def test_native_call_and_python_call_agree_on_arguments() -> None:
    style = StyleBuilder(mode=ColorMode.ANSI_16).red
    assert style() == ""
    assert style.__call__("a") == style("a")
    assert style("a", "b", sep="/") == style("a/b")
    assert style("a", mode=ColorMode.NO_COLOR) == "a"

    class Text(str):
        def __str__(self) -> str:
            return "custom"

    assert style(Text("a")) == style("custom")
    with pytest.raises(TypeError):
        getattr(style, "__call__")("a", unexpected=True)


def test_derived_style_does_not_inherit_render_cache() -> None:
    base = StyleBuilder(mode=ColorMode.TRUE_COLOR).extend(accent="blue")
    parent = base.red.visible.link("https://example.org")
    original = parent("x\x1b[39my")
    child = parent.on.green.bold.accent
    assert child("x") == base.rgb("blue").on.green.bold.visible.link(
        "https://example.org"
    )("x")
    assert child("x", mode=ColorMode.NO_COLOR) == ""
    assert parent("x\x1b[39my") == original
    assert child.extensions == parent.extensions


def test_rgb_cache_checks_channel_types_before_reuse() -> None:
    style = StyleBuilder(mode=ColorMode.TRUE_COLOR)
    assert style.rgb(1, 0, 0)("x") == style.rgb((1, 0, 0))("x")
    with pytest.raises(TypeError):
        style.rgb((True, 0, 0))
    with pytest.raises(TypeError):
        style.rgb(1, False, 0)
    assert style.color256(1)("x") != style.rgb(1, 0, 0)("x")


@pytest.mark.parametrize("length", [15, 16, 17, 31, 32, 63, 64, 65, 127, 128, 129])
def test_control_bytes_at_block_boundaries(length: int) -> None:
    base = StyleBuilder(mode=ColorMode.ANSI_16)
    style = base.red.bold
    style("warm")
    for marker in ("\x1b[0m", "\n", "\r\n", "\0", "é"):
        for offset in range(length - len(marker) + 1):
            value = "a" * offset + marker + "b" * (length - offset - len(marker))
            assert style(value) == render(style, value)


def test_transition_cache_tracks_parent() -> None:
    enabled = StyleBuilder(mode=ColorMode.ANSI_16)
    disabled = enabled.color_mode(ColorMode.NO_COLOR)
    for parent in (enabled, disabled, enabled):
        child = parent.red
        assert parent.red is child
        assert child.mode == parent.mode
        assert child("x") == render(child, "x")
    assert enabled.red.link("https://example.com").bold.url == "https://example.com"


def test_long_and_non_ascii_codes_fall_back_after_warmup() -> None:
    base = StyleBuilder(mode=ColorMode.TRUE_COLOR).red.bold
    for url in ("x" * 100, "é", "🔥"):
        style = base.link(url)
        for value in ("warm", "text", "é" * 64, "a\x1b[0mb"):
            assert style(value) == render(style, value)


@pytest.mark.parametrize("unit", ["x", "é", "я", "🙂", "\udfff"])
def test_wide_copy_tails_and_embedded_controls(unit: str) -> None:
    base = StyleBuilder(mode=ColorMode.TRUE_COLOR)
    for style in (base, base.red.bold, base.on.rgb(100, 40, 30).dim):
        style("warm")
        for size in range(1, 131):
            body = unit * size
            for text in (body, body + "\x1b[0m", body + "\r\n" + unit, "\0" + body):
                expected = render(style, text)
                actual = style(text)
                assert actual == expected
                assert hash(actual) == hash(expected)


def test_combined_reset_and_shared_closing_codes() -> None:
    base = StyleBuilder(mode=ColorMode.ANSI_16)
    style = base.reset.red.bold.dim.underline.double_underline
    for text in (
        "🙂\x1b[22m\x1b[24mя\x1b[0m\r\n",
        "\x1b[24m\r\n\x1b[22m\n\x1b[39m\x1b[0m" * 25,
        "é\x1b[\x1b[22m\x1b[1;0m\r\x1b[24m",
        "\udfff\x1b[0m",
    ):
        assert style(text) == render(style, text)


def test_lazy_exports_keep_import_time_choices() -> None:
    import subprocess
    import sys

    subprocess.run(
        [
            sys.executable,
            "-c",
            """
import os
import sys
import pickle
os.environ["FORCE_COLOR"] = "1"
import coloredstrings as cs
assert "coloredstrings.style_builder" not in sys.modules
os.environ["FORCE_COLOR"] = "0"
from coloredstrings import *
from coloredstrings._native import StyleBase
assert isinstance(style, StyleBase)
assert style.mode == ColorMode.ANSI_16
assert StyleBuilder().mode == ColorMode.NO_COLOR
assert cs.red is red and grey is gray is bright_black
assert cs.ColorMode is cs.types.ColorMode
assert pickle.loads(pickle.dumps(cs.ColorMode.ANSI_16)) is ColorMode.ANSI_16
assert all(getattr(cs, key) is globals()[key] for key in cs.__all__)
assert cs.strip_ansi(cs.red("hello")) == "hello"
assert cs.orange("test") == cs.style.orange("test")
from importlib import reload
reload(cs)
assert cs.style.mode == ColorMode.NO_COLOR
assert cs.red("test") == "test"
""",
        ],
        check=True,
    )


@pytest.mark.parametrize("unit", ["x", "é", "я", "🙂", "\udfff"])
def test_long_copy_alignment_and_control_detection(unit: str) -> None:
    base = StyleBuilder(mode=ColorMode.TRUE_COLOR)
    for style in (base, base.red, base.red.bold, base.rgb(100, 20, 3).underline):
        style("warm")
        for size in (1023, 1024, 1025, 1055, 1087, 4096, 4127):
            text = unit * size
            assert style(text) == render(style, text)
            for offset in (0, 7, 16, 63, 512, size - 6, size - 1):
                for code in ("\n", "\x1b[0m"):
                    value = text[:offset] + code + text[offset:]
                    assert style(value) == render(style, value)


@pytest.mark.parametrize("padding", range(8))
def test_single_style_restore_word_boundaries(padding: int) -> None:
    base = StyleBuilder(mode=ColorMode.TRUE_COLOR)
    for style in (base.red, base.reset.red, base.bold, base.on.blue, base.rgb(2, 4, 6)):
        style("warm")
        for count in (1, 2, 16, 17, 40):
            for code in ("\x1b[0m", "\x1b[22m", "\x1b[39m", "\x1b[49m"):
                for tail in ("\0\x1c", "\x1b[0", "after\r\n"):
                    text = "a" * padding + code * count + tail
                    assert style(text) == render(style, text)


def test_no_typing_or_dataclasses_on_render_path() -> None:
    import subprocess
    import sys

    subprocess.run(
        [
            sys.executable,
            "-c",
            r"""
import sys
before = set(sys.modules)
import coloredstrings as cs
style = cs.color_mode(cs.ColorMode.TRUE_COLOR)
assert style.red.bold("hello") == "\x1b[31m\x1b[1mhello\x1b[22m\x1b[39m"
assert style.red.link("https://example.com")("x")
assert style.extend(warn=style.red).warn("x") == style.red("x")
assert cs.rgb is cs.rgb
assert style.rgb(1, 2, 3).underline("x")
assert style.coral("x") == style.rgb("#ff7f50")("x")
assert not (set(sys.modules) - before) & {"dataclasses", "typing", "coloredstrings.stylize"}
""",
        ],
        check=True,
    )


def test_transition_preserves_incremental_attribute_order() -> None:
    from coloredstrings.types import Attribute

    style = StyleBuilder(mode=ColorMode.ANSI_16)
    attrs: frozenset[Attribute] = frozenset()
    for attr in Attribute:
        attrs = attrs.union((attr,))
        style = getattr(style, attr.name.lower())
        assert tuple(style.attrs) == tuple(attrs)
        assert style("x") == StyleBuilder(mode=style.mode, attrs=attrs)("x")


def test_rgb_channels_are_immutable() -> None:
    style = StyleBuilder(mode=ColorMode.TRUE_COLOR).rgb(10, 20, 30)
    assert style("x") == "\x1b[38;2;10;20;30mx\x1b[39m"
    with pytest.raises(AttributeError):
        setattr(style.fg, "r", 42)
    assert style("x") == "\x1b[38;2;10;20;30mx\x1b[39m"


def test_disabled_native_fast_path(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(*args: object, **kwargs: object) -> str:
        raise AssertionError("disabled style invoked the Python renderer")

    base = StyleBuilder(mode=ColorMode.NO_COLOR)
    monkeypatch.setattr(StyleBuilder, "_render_args", fail)
    for style in (base.red.bold, base.link("url")):
        for text in ("", "x", "🌈\r\n\x1b[0m", "\udfff"):
            assert style(text) == text
            assert style.visible(text) == ""


def test_style_descriptor_cannot_be_shadowed() -> None:
    style = StyleBuilder(mode=ColorMode.ANSI_16)
    with pytest.raises(AttributeError):
        setattr(style, "red", style.green)


def test_all_two_digit_closures_and_partial_escapes() -> None:
    base = StyleBuilder(mode=ColorMode.TRUE_COLOR)
    style = base.red.bold.dim.italic.underline.on.yellow
    for i in range(100):
        for suffix in ("m", "", "\r\n", ";0m", "m\x1b[0m"):
            text = f"🌈\x1b[{i:02}{suffix}Привет\r\n"
            assert style(text) == render(style, text)


def test_native_compilation_including_overrides(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from coloredstrings import stylize

    style = (
        StyleBuilder(mode=ColorMode.TRUE_COLOR)
        .rgb(10, 20, 30)
        .on.color256(196)
        .bold.dim
    )
    values = ("a", "🌈\r\n\x1b[0m\x1b[22mb", "a\x1b[39mb")
    expected = {
        (mode, text): render(style, text, mode=mode)
        for mode in ColorMode
        for text in values
    }

    def fail(*args: object, **kwargs: object) -> str:
        raise AssertionError("style used Python ANSI compilation")

    monkeypatch.setattr(stylize, "stylize", fail)
    for mode in [*ColorMode, *reversed(list(ColorMode))]:
        for text in values:
            assert style(text, mode=mode) == expected[mode, text]
            assert style(text) == expected[ColorMode.TRUE_COLOR, text]
            assert style(text, "", sep="", mode=mode) == expected[mode, text]


def test_short_blocks_preserve_controls_and_unicode() -> None:
    base = StyleBuilder(mode=ColorMode.TRUE_COLOR)
    for style in (
        base,
        base.red,
        base.red.bold,
        base.on.rgb(254, 142, 38).underline,
        base.link("x"),
        base.reset.dim,
    ):
        for length in range(1, 67):
            for unit in ("x", "é", "я", "🌈"):
                text = unit * length
                assert style(text) == render(style, text)
            for pos in range(length):
                for marker in ("\n", "\x1b", "\x00"):
                    text = "x" * pos + marker + "x" * (length - pos - 1)
                    assert style(text) == render(style, text)


def test_native_rgb_keys_and_cache_lifetime() -> None:
    base = StyleBuilder(mode=ColorMode.TRUE_COLOR)
    first = base.rgb(1, 2, 3)
    assert base.rgb((1, 2, 3)) is first
    assert base.rgb(color=1, g=2, b=3) is first
    assert base.color256(1)("x") != first("x")
    assert base.rgb("CORAL")("x") == base.rgb(" #FF7F50 ")("x")
    assert base.on.rgb("coral")("x") == base.on.rgb(255, 127, 80)("x")
    assert base.extend(info="coral").info("x") == base.rgb("coral")("x")
    assert base.link("url").rgb(1, 2, 3).url == "url"
    assert first.rgb(4, 5, 6) is not first.rgb(4, 5, 6)


def test_repeated_attribute_union_preserves_order() -> None:
    from coloredstrings.types import Attribute

    attrs: frozenset[Attribute] = frozenset()
    style = StyleBuilder(mode=ColorMode.ANSI_16)
    for attr in [*Attribute, *Attribute]:
        style = getattr(style, attr.name.lower())
        attrs = attrs.union((attr,))
        assert tuple(style.attrs) == tuple(attrs)
        assert style("before\x1b[22mafter") == render(style, "before\x1b[22mafter")


def test_long_blocks_and_nested_line_boundaries() -> None:
    base = StyleBuilder(mode=ColorMode.TRUE_COLOR)
    for style in (
        base.red,
        base.red.bold,
        base.reset.dim,
        base.on.rgb(9, 20, 200).italic,
    ):
        for length in (65, 255, 256, 257, 1023, 1024, 1025, 4095, 4096, 4097):
            for unit in ("x", "é", "я", "🌈"):
                text = unit * length
                assert style(text) == render(style, text)
            for pos in (0, 15, 16, 63, 64, length // 2, length - 1):
                for marker in ("\n", "\r\n", "\x1b[0m", "\x1b[39m", "\x1b[22m"):
                    text = "a" * pos + marker + "b" * (length - pos - 1)
                    assert style(text) == render(style, text)


def test_nested_scan_handles_every_byte_alignment() -> None:
    style = StyleBuilder(mode=ColorMode.TRUE_COLOR).red.bold
    for offset in range(8):
        for tail in ("\x1b", "\x1b[", "\x1b[0", "\x1b[22", "\r", "\n"):
            line = "x" * offset + "\x1b[34méя🌈\x1b[39m\r\n\x00\x1c\x1b[0m\n"
            text = line * 24 + tail
            assert style(text) == render(style, text)


def test_extension_snapshots_are_read_only() -> None:
    import operator

    from coloredstrings.style_builder import StyleExtension

    source: dict[str, StyleExtension] = {"ok": "green"}
    parent = StyleBuilder(mode=ColorMode.TRUE_COLOR, extensions=source)
    child = parent.bold
    source["ok"] = "red"
    assert parent.extensions["ok"] == child.extensions["ok"] == "green"
    assert StyleBuilder(extensions=child.extensions).extensions == parent.extensions
    with pytest.raises(TypeError):
        operator.setitem(getattr(child, "extensions"), "ok", "red")
    assert parent.extend(ok="red").ok("x") == parent.rgb("red")("x")
    assert parent.extensions["ok"] == "green"
    assert StyleBuilder(mode=None, extensions=None).extensions == {}


def test_ordered_stylize_and_surrogate_links() -> None:
    from coloredstrings.stylize import code_pair, stylize
    from coloredstrings.types import Ansi16Color, Attribute

    attrs = [Attribute.DIM, Attribute.BOLD, Attribute.DIM]
    assert stylize("x", attrs=iter(attrs)) == "\x1b[2m\x1b[1m\x1b[2mx" + "\x1b[22m" * 3
    assert code_pair(Ansi16Color.GREEN, True).start == "\x1b[42m"
    base = StyleBuilder(mode=ColorMode.TRUE_COLOR)
    for url in ("url", "x\udfff"):
        style = base.red.bold.link(url)
        for text in ("\ud800\r\n\x1b[0m🌈\n", "\x1b]8;;\x1b\\\n", "\n\r\n"):
            assert style(text) == render(style, text)


@pytest.mark.parametrize("unit", ["x", "é"])
def test_long_lines_detect_controls_across_blocks(unit: str) -> None:
    base = StyleBuilder(mode=ColorMode.TRUE_COLOR)
    for style in (base.red, base.red.bold, base.rgb(123, 45, 67)):
        for length in (
            1023,
            1024,
            1025,
            1087,
            1152,
            1279,
            1280,
            8192,
            16385,
            65535,
            65536,
            65537,
        ):
            line = unit * length
            assert style(line) == render(style, line)
            for offset in (1, 63, 64, 127, 255, 256, 511, length - 65, length - 1):
                for marker in ("\n", "\x1b[39m"):
                    text = line[:offset] + marker + line[offset + len(marker) :]
                    assert style(text) == render(style, text)
