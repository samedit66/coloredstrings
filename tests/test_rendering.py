import inspect
import pickle
from dataclasses import replace

import pytest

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
            assert style(text) == style._call_python(text)
        assert style(0, False, sep=":") == style._call_python(0, False, sep=":")
        assert style("x", mode=ColorMode.TRUE_COLOR) == style._call_python(
            "x", mode=ColorMode.TRUE_COLOR
        )


def test_style_round_trip_after_use() -> None:
    style = StyleBuilder(mode=ColorMode.TRUE_COLOR).red.bold
    expected = style("x")
    restored = pickle.loads(pickle.dumps(style))
    assert restored == style
    assert restored("x") == expected
    assert replace(style, mode=ColorMode.NO_COLOR)("x") == "x"
    assert list(inspect.signature(style).parameters) == ["args", "sep", "mode"]
    assert "mode" in inspect.signature(StyleBuilder).parameters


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
    expected = [style._call_python(text) for text in inputs]
    if StyleBuilder.__base__ is not object:

        def fail(*args: object, **kwargs: object) -> str:
            raise AssertionError("nested ANSI rendering fell back to Python")

        monkeypatch.setattr(StyleBuilder, "_call_python", fail)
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


def test_derived_style_preserves_subclass_fields() -> None:
    from dataclasses import dataclass

    @dataclass(frozen=True)
    class CustomStyle(StyleBuilder):
        label: str = ""

    styled = CustomStyle(label="test").on.bold.rgb(1, 2, 3)
    assert isinstance(styled, CustomStyle)
    assert styled.label == "test"


@pytest.mark.parametrize("unit", ["a", "é", "я", "🙂", "\udfff", "\0"])
@pytest.mark.parametrize("length", [1, 64, 65, 1024])
def test_unicode_storage_boundaries(unit: str, length: int) -> None:
    base = StyleBuilder(mode=ColorMode.TRUE_COLOR)
    text = unit * length
    for style in (base, base.red, base.link("https://example.org/📚")):
        result = style(text)
        expected = style._call_python(text)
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
            assert style(value) == style._call_python(value)


def test_transition_cache_preserves_property_and_parent() -> None:
    red = StyleBuilder.red
    assert isinstance(red, property)
    enabled = StyleBuilder(mode=ColorMode.ANSI_16)
    disabled = enabled.color_mode(ColorMode.NO_COLOR)
    for parent in (enabled, disabled, enabled):
        child = parent.red
        assert parent.red is child
        assert red.__get__(parent) is child
        assert child.mode == parent.mode
        assert child("x") == child._call_python("x")
    assert enabled.red.link("https://example.com").bold.url == "https://example.com"


def test_long_and_non_ascii_codes_fall_back_after_warmup() -> None:
    base = StyleBuilder(mode=ColorMode.TRUE_COLOR).red.bold
    for url in ("x" * 100, "é", "🔥"):
        style = base.link(url)
        for value in ("warm", "text", "é" * 64, "a\x1b[0mb"):
            assert style(value) == style._call_python(value)


@pytest.mark.parametrize("unit", ["x", "é", "я", "🙂", "\udfff"])
def test_wide_copy_tails_and_embedded_controls(unit: str) -> None:
    base = StyleBuilder(mode=ColorMode.TRUE_COLOR)
    for style in (base, base.red.bold, base.on.rgb(100, 40, 30).dim):
        style("warm")
        for size in range(1, 131):
            body = unit * size
            for text in (body, body + "\x1b[0m", body + "\r\n" + unit, "\0" + body):
                expected = style._call_python(text)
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
        assert style(text) == style._call_python(text)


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
os.environ["COLOREDSTRINGS_PURE_PYTHON"] = "1"
import coloredstrings as cs
assert "coloredstrings.style_builder" not in sys.modules
os.environ["FORCE_COLOR"] = "0"
os.environ.pop("COLOREDSTRINGS_PURE_PYTHON")
from coloredstrings import *
assert StyleBuilder.__base__ is object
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
            assert style(text) == style._call_python(text)
            for offset in (0, 7, 16, 63, 512, size - 6, size - 1):
                for code in ("\n", "\x1b[0m"):
                    value = text[:offset] + code + text[offset:]
                    assert style(value) == style._call_python(value)


@pytest.mark.parametrize("padding", range(8))
def test_single_style_restore_word_boundaries(padding: int) -> None:
    base = StyleBuilder(mode=ColorMode.TRUE_COLOR)
    for style in (base.red, base.reset.red, base.bold, base.on.blue, base.rgb(2, 4, 6)):
        style("warm")
        for count in (1, 2, 16, 17, 40):
            for code in ("\x1b[0m", "\x1b[22m", "\x1b[39m", "\x1b[49m"):
                for tail in ("\0\x1c", "\x1b[0", "after\r\n"):
                    text = "a" * padding + code * count + tail
                    assert style(text) == style._call_python(text)


@pytest.mark.skipif(StyleBuilder.__base__ is object, reason="native extension required")
@pytest.mark.parametrize("operation", ["repr", "replace", "freeze", "subclass"])
def test_cold_native_render_and_deferred_dataclass(operation: str) -> None:
    import subprocess
    import sys

    subprocess.run(
        [
            sys.executable,
            "-c",
            r"""
import os
import sys
os.environ["FORCE_COLOR"] = "1"
before = set(sys.modules)
import coloredstrings as cs
style = cs.red.bold
assert style("hello") == "\x1b[31m\x1b[1mhello\x1b[22m\x1b[39m"
assert cs.red.link("https://example.com")("x")
assert cs.style.extend(warn=style).warn("x") == style("x")
assert not (set(sys.modules) - before) & {"dataclasses", "typing"}
assert cs.style.rgb(1, 2, 3).underline("x")
assert "typing" in sys.modules
assert "dataclasses" not in set(sys.modules) - before
import dataclasses
operation = sys.argv[1]
if operation == "freeze":
    try:
        style.url = "bad"
    except dataclasses.FrozenInstanceError:
        pass
    else:
        raise AssertionError("style was mutable")
elif operation == "repr":
    assert repr(style).startswith("StyleBuilder(")
elif operation == "subclass":
    @dataclasses.dataclass(frozen=True)
    class Child(cs.StyleBuilder):
        field: int = 0
    assert Child(field=4).green.field == 4
else:
    assert dataclasses.replace(style, url="x").url == "x"
assert dataclasses.is_dataclass(style)
assert dataclasses.is_dataclass(cs.types.Ansi16Code)
assert dataclasses.fields(style)[-1].name == "url"
assert cs.StyleBuilder().extensions is not cs.StyleBuilder().extensions
assert style == cs.style.red.bold
import typing
assert len(typing.get_overloads(cs.rgb)) == 2
assert len(typing.get_overloads(cs.StyleBuilder.rgb)) == 2
assert typing.get_type_hints(cs.StyleBuilder.for_stream)["stream"] is typing.TextIO
assert typing.get_type_hints(cs.color_support.detect_color_support)["stream"] == typing.TextIO | None
assert style("hello") == "\x1b[31m\x1b[1mhello\x1b[22m\x1b[39m"
""",
            operation,
        ],
        check=True,
    )


@pytest.mark.parametrize("lookup", ["cs.rgb", "cs.style.rgb", "cs.StyleBuilder.rgb"])
def test_first_rgb_lookup_registers_overloads(lookup: str) -> None:
    import subprocess
    import sys

    subprocess.run(
        [
            sys.executable,
            "-c",
            f"""
import sys
import coloredstrings as cs
saved = {lookup}
assert "typing" in sys.modules
assert type(saved.__module__) is str
assert saved.__module__ == "coloredstrings.style_builder"
from typing import clear_overloads, get_overloads
declarations = get_overloads(saved)
assert len(declarations) == 2, declarations
assert get_overloads(cs.rgb) == declarations
assert cs.rgb is cs.rgb
assert cs.style.rgb.__func__ is cs.StyleBuilder.rgb
import pickle
assert pickle.loads(pickle.dumps(cs.StyleBuilder.rgb)) is cs.StyleBuilder.rgb
clear_overloads()
assert cs.rgb(5, 6, 7)("foo")
assert get_overloads(saved) == []
""",
        ],
        check=True,
    )


def test_clear_overloads_before_first_rgb_introspection() -> None:
    import subprocess
    import sys

    subprocess.run(
        [
            sys.executable,
            "-c",
            """
from coloredstrings import rgb
from typing import clear_overloads, get_overloads
clear_overloads()
assert get_overloads(rgb) == []
""",
        ],
        check=True,
    )
