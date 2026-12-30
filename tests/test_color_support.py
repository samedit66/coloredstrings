import os
import sys
from pathlib import Path
from unittest import mock

import pytest

from coloredstrings.color_support import _get_env_force_color, detect_color_support
from coloredstrings.types import ColorMode


@pytest.fixture(autouse=True)
def default_platform(monkeypatch: pytest.MonkeyPatch) -> None:
    # Unix heuristic tests must not depend on the host running pytest.
    monkeypatch.setattr("platform.system", lambda: "Darwin")


@mock.patch.dict(os.environ, {}, clear=True)
def test_env_force_color__missing() -> None:
    assert _get_env_force_color() is None


@mock.patch.dict(os.environ, {"FORCE_COLOR": "illegal"}, clear=True)
def test_env_force_color__illegal_string() -> None:
    assert _get_env_force_color() is None


@mock.patch.dict(os.environ, {"FORCE_COLOR": ""}, clear=True)
def test_env_force_color__empty_string() -> None:
    assert _get_env_force_color() == ColorMode.ANSI_16


@mock.patch.dict(os.environ, {"FORCE_COLOR": "true"}, clear=True)
def test_env_force_color__true() -> None:
    assert _get_env_force_color() == ColorMode.ANSI_16


@mock.patch.dict(os.environ, {"FORCE_COLOR": "TRUE"}, clear=True)
def test_env_force_color__true_not_lower_case() -> None:
    assert _get_env_force_color() == ColorMode.ANSI_16


@mock.patch.dict(os.environ, {"FORCE_COLOR": "false"}, clear=True)
def test_env_force_color__false() -> None:
    assert _get_env_force_color() == ColorMode.NO_COLOR


@mock.patch.dict(os.environ, {"FORCE_COLOR": "FALSE"}, clear=True)
def test_env_force_color__false_not_lower_case() -> None:
    assert _get_env_force_color() == ColorMode.NO_COLOR


@mock.patch.dict(os.environ, {"FORCE_COLOR": "0"}, clear=True)
def test_env_force_color__0() -> None:
    assert _get_env_force_color() == ColorMode.NO_COLOR


@mock.patch.dict(os.environ, {"FORCE_COLOR": "1"}, clear=True)
def test_env_force_color__1() -> None:
    assert _get_env_force_color() == ColorMode.ANSI_16


@mock.patch.dict(os.environ, {"FORCE_COLOR": "2"}, clear=True)
def test_env_force_color__2() -> None:
    assert _get_env_force_color() == ColorMode.EXTENDED_256


@mock.patch.dict(os.environ, {"FORCE_COLOR": "3"}, clear=True)
def test_env_force_color__3() -> None:
    assert _get_env_force_color() == ColorMode.TRUE_COLOR


@mock.patch.dict(os.environ, {"FORCE_COLOR": "0"}, clear=True)
def test_detect_color_support__respects_force_color_0() -> None:
    assert detect_color_support() == ColorMode.NO_COLOR


@mock.patch.dict(os.environ, {"FORCE_COLOR": "1"}, clear=True)
def test_detect_color_support__respects_force_color_1() -> None:
    assert detect_color_support() == ColorMode.ANSI_16


@mock.patch.dict(os.environ, {"FORCE_COLOR": "2"}, clear=True)
def test_detect_color_support__respects_force_color_2() -> None:
    assert detect_color_support() == ColorMode.EXTENDED_256


@mock.patch.dict(os.environ, {"FORCE_COLOR": "3"}, clear=True)
def test_detect_color_support__respects_force_color_3() -> None:
    assert detect_color_support() == ColorMode.TRUE_COLOR


@mock.patch.dict(os.environ, {"COLORTERM": "truecolor"}, clear=True)
def test_redirected_output_has_no_color(tmp_path: Path) -> None:
    with (tmp_path / "output.txt").open("w") as stream:
        assert detect_color_support(stream) == ColorMode.NO_COLOR


@mock.patch.dict(os.environ, {"TERM": "dumb"}, clear=True)
@mock.patch("sys.stdout.isatty", lambda: True)
def test_detect_color_support__dumb_terminal() -> None:
    assert detect_color_support(sys.stdout) == ColorMode.NO_COLOR


@mock.patch.dict(os.environ, {}, clear=True)
@mock.patch("sys.stdout.isatty", lambda: True)
@mock.patch("platform.system", lambda: "Windows")
@mock.patch("platform.version", lambda: "brokenversion")
def test_detect_color_support__windows_broken_version_1() -> None:
    assert detect_color_support(sys.stdout) == ColorMode.ANSI_16


@mock.patch.dict(os.environ, {}, clear=True)
@mock.patch("sys.stdout.isatty", lambda: True)
@mock.patch("platform.system", lambda: "Windows")
@mock.patch("platform.version", lambda: "broken.but.with-two-dots")
def test_detect_color_support__windows_broken_version_2() -> None:
    assert detect_color_support(sys.stdout) == ColorMode.ANSI_16


@mock.patch.dict(os.environ, {}, clear=True)
@mock.patch("sys.stdout.isatty", lambda: True)
@mock.patch("platform.system", lambda: "Windows")
@mock.patch("platform.version", lambda: "10.0.10586")
def test_detect_color_support__windows_min_build_for_256_colors() -> None:
    assert detect_color_support(sys.stdout) == ColorMode.EXTENDED_256


@mock.patch.dict(os.environ, {}, clear=True)
@mock.patch("sys.stdout.isatty", lambda: True)
@mock.patch("platform.system", lambda: "Windows")
@mock.patch("platform.version", lambda: "10.0.14931")
def test_detect_color_support__windows_min_build_for_true_colors() -> None:
    assert detect_color_support(sys.stdout) == ColorMode.TRUE_COLOR


@mock.patch.dict(os.environ, {"CI": "true"}, clear=True)
@mock.patch("sys.stdout.isatty", lambda: True)
def test_detect_color_support__ci_env_unknown() -> None:
    assert detect_color_support(sys.stdout) == ColorMode.NO_COLOR


@mock.patch.dict(os.environ, {"CI": "true", "TRAVIS": "true"}, clear=True)
@mock.patch("sys.stdout.isatty", lambda: True)
def test_detect_color_support__ci_env_known() -> None:
    assert detect_color_support(sys.stdout) == ColorMode.ANSI_16


@mock.patch.dict(os.environ, {"TEAMCITY_VERSION": "9.0.5 (build 32523)"}, clear=True)
@mock.patch("sys.stdout.isatty", lambda: True)
def test_detect_color_support__team_city_below_9_1() -> None:
    assert detect_color_support(sys.stdout) == ColorMode.NO_COLOR


@mock.patch.dict(os.environ, {"TEAMCITY_VERSION": "9.1.0 (build 32523)"}, clear=True)
@mock.patch("sys.stdout.isatty", lambda: True)
def test_detect_color_support__team_city_above_9_1() -> None:
    assert detect_color_support(sys.stdout) == ColorMode.ANSI_16


@mock.patch.dict(os.environ, {"COLORTERM": "truecolor"}, clear=True)
@mock.patch("sys.stdout.isatty", lambda: True)
def test_detect_color_support__colorterm_truecolor() -> None:
    assert detect_color_support(sys.stdout) == ColorMode.TRUE_COLOR


@mock.patch.dict(
    os.environ,
    {"TERM_PROGRAM": "iTerm.app", "TERM_PROGRAM_VERSION": "2.9.3"},
    clear=True,
)
@mock.patch("sys.stdout.isatty", lambda: True)
def test_detect_color_support__iterm_below_3() -> None:
    assert detect_color_support(sys.stdout) == ColorMode.EXTENDED_256


@mock.patch.dict(
    os.environ,
    {"TERM_PROGRAM": "iTerm.app", "TERM_PROGRAM_VERSION": "3.0.10"},
    clear=True,
)
@mock.patch("sys.stdout.isatty", lambda: True)
def test_detect_color_support__iterm_above_3() -> None:
    assert detect_color_support(sys.stdout) == ColorMode.TRUE_COLOR


@mock.patch.dict(
    os.environ,
    {"TERM_PROGRAM": "iTerm.app", "TERM_PROGRAM_VERSION": "broken"},
    clear=True,
)
@mock.patch("sys.stdout.isatty", lambda: True)
def test_detect_color_support__iterm_broken_version() -> None:
    assert detect_color_support(sys.stdout) == ColorMode.ANSI_16


@mock.patch.dict(os.environ, {"TERM_PROGRAM": "iTerm.app"}, clear=True)
@mock.patch("sys.stdout.isatty", lambda: True)
def test_detect_color_support__iterm_unknown_version() -> None:
    assert detect_color_support(sys.stdout) == ColorMode.ANSI_16


@mock.patch.dict(os.environ, {"TERM_PROGRAM": "Apple_Terminal"}, clear=True)
@mock.patch("sys.stdout.isatty", lambda: True)
def test_detect_color_support__apple_terminal() -> None:
    assert detect_color_support(sys.stdout) == ColorMode.EXTENDED_256


@mock.patch.dict(os.environ, {"TERM_PROGRAM": "unknown"}, clear=True)
@mock.patch("sys.stdout.isatty", lambda: True)
def test_detect_color_support__unknown_term_program() -> None:
    assert detect_color_support(sys.stdout) == ColorMode.ANSI_16


@mock.patch.dict(os.environ, {"TERM": "xterm-256color"}, clear=True)
@mock.patch("sys.stdout.isatty", lambda: True)
def test_detect_color_support__term_256() -> None:
    assert detect_color_support(sys.stdout) == ColorMode.EXTENDED_256


@mock.patch.dict(os.environ, {"TERM": "xterm"}, clear=True)
@mock.patch("sys.stdout.isatty", lambda: True)
def test_detect_color_support__term_basic() -> None:
    assert detect_color_support(sys.stdout) == ColorMode.ANSI_16


@mock.patch.dict(os.environ, {"COLORTERM": ""}, clear=True)
@mock.patch("sys.stdout.isatty", lambda: True)
def test_detect_color_support__colorterm() -> None:
    assert detect_color_support(sys.stdout) == ColorMode.ANSI_16


@mock.patch.dict(os.environ, {}, clear=True)
@mock.patch("sys.stdout.isatty", lambda: True)
def test_detect_color_support__fall_back_to_no_colors_without_any_indicators() -> None:
    assert detect_color_support(sys.stdout) == ColorMode.NO_COLOR


@mock.patch.dict(os.environ, {"CLICOLOR_FORCE": "1"}, clear=True)
def test_detect_color_support__respect_clicolor_force() -> None:
    assert detect_color_support() == ColorMode.ANSI_16


@mock.patch.dict(os.environ, {"CLICOLOR": "1"}, clear=True)
@mock.patch("sys.stdout.isatty", lambda: True)
def test_detect_color_support__respect_clicolor() -> None:
    assert detect_color_support() == ColorMode.ANSI_16


@mock.patch("sys.argv", ["--no-color"])
def test_detect_color_support__no_color_cli_flag() -> None:
    assert detect_color_support() == ColorMode.NO_COLOR


@mock.patch("sys.argv", ["--color"])
def test_detect_color_support__color_cli_flag() -> None:
    assert detect_color_support() == ColorMode.ANSI_16


@mock.patch.dict(os.environ, {}, clear=True)
@mock.patch("platform.system", lambda: "Windows")
@mock.patch("platform.version", lambda: "10.0.19045")
def test_windows_redirected_output_has_no_color(tmp_path: Path) -> None:
    with (tmp_path / "output.txt").open("w") as stream:
        assert detect_color_support(stream) == ColorMode.NO_COLOR


@mock.patch.dict(os.environ, {"COLORTERM": "truecolor"}, clear=True)
@mock.patch("sys.argv", ["app"])
def test_detection_uses_current_stdout(monkeypatch: pytest.MonkeyPatch) -> None:
    import io

    from coloredstrings import StyleBuilder

    class Tty(io.StringIO):
        def isatty(self) -> bool:
            return True

    monkeypatch.setattr(sys, "stdout", Tty())
    assert detect_color_support() == ColorMode.TRUE_COLOR
    terminal = StyleBuilder.for_stream(sys.stdout)
    pipe = StyleBuilder.for_stream(io.StringIO())
    assert terminal.mode == ColorMode.TRUE_COLOR
    assert pipe.red("x") == "x"
    monkeypatch.setattr(sys, "stdout", io.StringIO())
    assert detect_color_support() == ColorMode.NO_COLOR
    assert terminal.mode == ColorMode.TRUE_COLOR


@mock.patch.dict(os.environ, {"CLICOLOR": "1"}, clear=True)
@mock.patch("sys.argv", ["app"])
def test_clicolor_handles_unavailable_isatty() -> None:
    import io

    stream = io.StringIO()
    stream.close()
    assert detect_color_support(stream) == ColorMode.NO_COLOR


@pytest.mark.parametrize(
    ("env", "tty", "expected"),
    [
        ({"FORCE_COLOR": "0", "CLICOLOR_FORCE": "3"}, True, ColorMode.NO_COLOR),
        ({"NO_COLOR": "1", "CLICOLOR_FORCE": "3"}, True, ColorMode.NO_COLOR),
        ({"CLICOLOR": "1", "TERM": "dumb"}, True, ColorMode.ANSI_16),
        ({"TERM": "dumb", "CI": "1", "TRAVIS": "1"}, True, ColorMode.NO_COLOR),
        ({"CI": "", "GITHUB_ACTIONS": ""}, False, ColorMode.ANSI_16),
        ({"CI": "1", "TEAMCITY_VERSION": "10.0"}, True, ColorMode.NO_COLOR),
        ({"TEAMCITY_VERSION": "9.1.0"}, False, ColorMode.ANSI_16),
        ({"TEAMCITY_VERSION": "", "COLORTERM": "24bit"}, True, ColorMode.NO_COLOR),
        ({"COLORTERM": "24BIT", "TERM_PROGRAM": "unknown"}, True, ColorMode.TRUE_COLOR),
        ({"TERM_PROGRAM": "", "TERM": "xterm-256color"}, True, ColorMode.ANSI_16),
        (
            {"TERM_PROGRAM": "Apple_Terminal", "TERM_PROGRAM_VERSION": "bad"},
            True,
            ColorMode.ANSI_16,
        ),
        ({"COLORTERM": "", "TERM": "screen-256"}, True, ColorMode.EXTENDED_256),
    ],
)
def test_detection_precedence(
    env: dict[str, str], tty: bool, expected: ColorMode
) -> None:
    with (
        mock.patch.dict(os.environ, env, clear=True),
        mock.patch.object(sys.stdout, "isatty", return_value=tty),
    ):
        assert detect_color_support(sys.stdout) == expected


@mock.patch.dict(os.environ, {"CI": "1", "GITHUB_ACTIONS": "1"}, clear=True)
@mock.patch("platform.system", lambda: "Windows")
@mock.patch("platform.version", lambda: "10.0.19045")
def test_windows_precedes_ci() -> None:
    with mock.patch.object(sys.stdout, "isatty", return_value=True):
        assert detect_color_support(sys.stdout) == ColorMode.TRUE_COLOR
    with mock.patch.object(sys.stdout, "isatty", return_value=False):
        assert detect_color_support(sys.stdout) == ColorMode.NO_COLOR
