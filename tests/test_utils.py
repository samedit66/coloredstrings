import subprocess
import sys

import pytest

from coloredstrings import utils


def test_strip_ansi_leaves_palette_lazy() -> None:
    subprocess.run(
        [
            sys.executable,
            "-c",
            """
import coloredstrings as cs
assert cs.strip_ansi("\\x1b[31mred\\x1b[0m") == "red"
assert "_NAMED_COLORS" not in vars(cs.utils)
from coloredstrings.utils import _NAMED_COLORS
assert _NAMED_COLORS["red"] == (255, 0, 0)
assert cs.utils._NAMED_COLORS is _NAMED_COLORS
assert not hasattr(cs.utils, "missing")
""",
        ],
        check=True,
    )


@pytest.mark.parametrize(
    "input_text, expected",
    [
        # no ANSI sequences -> unchanged
        ("plain text", "plain text"),
        # simple CSI color and reset sequences
        ("\x1b[31mred\x1b[0m", "red"),
        # multiple sequences interleaved with text
        ("A\x1b[1mB\x1b[22mC\x1b[4mD\x1b[24mE", "ABCDE"),
        # adjacent sequences only -> empty string
        ("\x1b[31m\x1b[0m", ""),
        # CSI sequence with multiple parameters and semicolons
        ("start\x1b[1;34;48mmid\x1b[0mend", "startmidend"),
        # sequences using final bytes other than 'm' (e.g. 'K' via CSI)
        ("line\x1b[2K\x1b[0m", "line"),
        # 7-bit C1 single-character sequence (ESC followed by a single byte in @-Z\-_)
        ("hello\x1bKworld", "helloworld"),
        ("\x1b72026 foo\x1b8", "2026 foo"),
        ("\x1bcfoo\x1b=bar\x1b>", "foobar"),
        ("\x1b(Bfoo\x1b(015", "foo15"),
        ("\x9b31mred\x9b0m", "red"),
        ("\x1b[38:2::255:0:0mfoo\x1b[5 q", "foo"),
        ("a\x1b]0;title\x07b\x1b]2;title\x1b\\c", "abc"),
        ("\x9d0;title\x9cfoo", "foo"),
        ("\x1b]8;;url\x1b\\caption\x1b]8;;\x07", "caption"),
        ("\x1b]8;;url\x07caption\x1b]8;;\x1b\\", "caption"),
        ("foo\x1b]0;unfinished", "foo\x1b]0;unfinished"),
        # unicode and non-ASCII characters preserved
        ("привет\x1b[31mмир\x1b[0m", "приветмир"),
    ],
)
def test_strip_ansi_parametrized(input_text, expected):
    assert utils.strip_ansi(input_text) == expected


def test_incomplete_escape_sequence_is_not_removed():
    # An incomplete CSI (no final byte) should not be matched/removed by the regex,
    # so the input should remain unchanged.
    incomplete = "hello\x1b["
    assert utils.strip_ansi(incomplete) == incomplete

    # ESC at end with a single char that is not in the single-byte removal set
    # (e.g. ESC followed by a lowercase letter outside the @-Z range)
    s = "tail\x1bq"
    assert utils.strip_ansi(s) == s


def test_multiple_mixed_sequences_removed_completely():
    input_text = "Start\x1b[31mred\x1b[0mMiddle\x1bKclear\x1b[1;4mstyle\x1b[0mEnd"
    assert utils.strip_ansi(input_text) == "StartredMiddleclearstyleEnd"


def test_strip_ansi_accepts_empty_string():
    assert utils.strip_ansi("") == ""


def test_strip_ansi_removes_link_and_preserves_caption():
    from coloredstrings import ColorMode, StyleBuilder

    style = StyleBuilder(mode=ColorMode.ANSI_16)
    caption = style.red.link("https://example.org")("docs")
    assert utils.strip_ansi(f"See {caption} now") == "See docs now"


def test_strip_preserves_surrogates_around_osc_and_csi() -> None:
    assert utils.strip_ansi("\ud800\x1b]8;;url\x1b\\x\x9b39m\udfff") == "\ud800x\udfff"
