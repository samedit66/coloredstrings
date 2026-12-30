from __future__ import annotations

import enum
import os
import sys


class ColorMode(enum.IntEnum):
    # Keep the original public path for pickles and introspection.
    __module__ = "coloredstrings.types"
    NO_COLOR = 0
    ANSI_16 = 1
    EXTENDED_256 = 2
    TRUE_COLOR = 3


def _prepare_output(mode: ColorMode, stream: object | None = None) -> ColorMode:
    """Enable Windows ANSI once per builder, leaving redirected streams alone."""
    if sys.platform == "win32" and mode != ColorMode.NO_COLOR:
        from ._native import enable_windows_vt

        if stream is None:
            stream = sys.stdout
            enable_windows_vt(sys.stderr)
        if enable_windows_vt(stream) is False:
            return ColorMode.NO_COLOR
    return mode


def detect_color_support(stream: object | None = None) -> ColorMode:
    """Detect color support for the given stream, defaulting to current stdout.

    Command-line flags take precedence over environment overrides. Windows
    capabilities then take precedence over CI and terminal hints.
    """
    if stream is None:
        stream = sys.stdout

    if "--no-color" in sys.argv:
        return ColorMode.NO_COLOR
    if "--color" in sys.argv:
        return ColorMode.ANSI_16

    forced = _get_env_force_color("FORCE_COLOR")
    if forced is not None:
        return forced
    if os.environ.get("NO_COLOR"):
        return ColorMode.NO_COLOR

    forced = _get_env_force_color("CLICOLOR_FORCE")
    if forced is not None:
        return forced

    try:
        is_tty = bool(getattr(stream, "isatty")())
    except Exception:
        is_tty = False

    if os.environ.get("CLICOLOR"):
        return ColorMode.ANSI_16 if is_tty else ColorMode.NO_COLOR

    term = os.environ.get("TERM", "")
    if term.lower() == "dumb":
        return ColorMode.NO_COLOR

    # Only CI can enable color on redirected output after explicit overrides.
    if not is_tty and "CI" not in os.environ and "TEAMCITY_VERSION" not in os.environ:
        return ColorMode.NO_COLOR

    import platform

    if platform.system() == "Windows":
        if not is_tty:
            return ColorMode.NO_COLOR
        try:
            return _windows_mode(platform.version())
        except Exception:
            # The system version can be unavailable or malformed.
            return ColorMode.ANSI_16

    if "CI" in os.environ:
        return _ci_mode()
    teamcity = os.environ.get("TEAMCITY_VERSION")
    if teamcity is not None:
        return _teamcity_mode(teamcity)
    if not is_tty:
        return ColorMode.NO_COLOR
    return _terminal_mode(term)


def _windows_mode(version: str) -> ColorMode:
    parts = version.split(".")
    if len(parts) >= 3 and int(parts[0]) >= 10:
        build = int(parts[2])
        if build >= 14931:
            return ColorMode.TRUE_COLOR
        if build >= 10586:
            return ColorMode.EXTENDED_256
    return ColorMode.ANSI_16


def _ci_mode() -> ColorMode:
    providers = (
        "TRAVIS",
        "CIRCLECI",
        "APPVEYOR",
        "GITLAB_CI",
        "GITHUB_ACTIONS",
        "BUILDKITE",
        "DRONE",
    )
    if (
        any(name in os.environ for name in providers)
        or os.environ.get("CI_NAME") == "codeship"
    ):
        return ColorMode.ANSI_16
    return ColorMode.NO_COLOR


def _teamcity_mode(version: str) -> ColorMode:
    import re

    if re.search(r"^(9\.(0*[1-9]\d*)\.|\d{2,}\.)", version):
        return ColorMode.ANSI_16
    return ColorMode.NO_COLOR


def _terminal_mode(term: str) -> ColorMode:
    colorterm = os.environ.get("COLORTERM")
    if colorterm:
        hint = colorterm.lower()
        if hint in ("truecolor", "24bit"):
            return ColorMode.TRUE_COLOR
        if hint == "ansi256":
            return ColorMode.EXTENDED_256
        if hint == "ansi":
            return ColorMode.ANSI_16

    program = os.environ.get("TERM_PROGRAM")
    if program is not None:
        return _program_mode(program, os.environ.get("TERM_PROGRAM_VERSION"))

    if term:
        import re

        if re.search(r"-256(color)?$", term):
            return ColorMode.EXTENDED_256
        if re.search(r"^(screen|xterm|vt100|vt220|rxvt)|color|ansi|cygwin|linux", term):
            return ColorMode.ANSI_16

    # Even an empty COLORTERM indicates basic ANSI support.
    return ColorMode.ANSI_16 if colorterm is not None else ColorMode.NO_COLOR


def _program_mode(program: str, version: str | None) -> ColorMode:
    if version:
        try:
            major = int(version.split(".", 1)[0])
        except ValueError:
            return ColorMode.ANSI_16
        if program == "iTerm.app":
            return ColorMode.TRUE_COLOR if major >= 3 else ColorMode.EXTENDED_256
    if program == "Apple_Terminal":
        return ColorMode.EXTENDED_256
    return ColorMode.ANSI_16


def _get_env_force_color(
    var_name: str = "FORCE_COLOR",
) -> ColorMode | None:
    """
    Interpret FORCE_COLOR/CLICOLOR_FORCE environment variable.

    Accepted values:
      - unset -> None (no forcing)
      - "" or "true" (case-insensitive) -> ANSI_16
      - "false" -> NO_COLOR
      - integer 0,1,2,3 -> NO_COLOR, ANSI_16, EXTENDED_256, TRUE_COLOR respectively
      - other -> None (ignored)
    """
    assert var_name in ("FORCE_COLOR", "CLICOLOR_FORCE")

    raw = os.environ.get(var_name)
    if raw is None:
        return None

    val = raw.strip().lower()

    # empty string or "true" => basic ANSI
    if val == "" or val == "true":
        return ColorMode.ANSI_16

    if val == "false":
        return ColorMode.NO_COLOR

    # numeric values: 0 -> none, 1 -> basic, 2 -> 256, 3+ -> truecolor
    try:
        n = int(val)
    except ValueError:
        return None

    if n <= 0:
        return ColorMode.NO_COLOR
    if n == 1:
        return ColorMode.ANSI_16
    if n == 2:
        return ColorMode.EXTENDED_256
    return ColorMode.TRUE_COLOR
