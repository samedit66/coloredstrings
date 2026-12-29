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
    """
    Detect the best ColorMode available for the given stream and environment.

    The function tries, in order:
     - `--no-color`, `--color` command line flags
     - FORCE_COLOR environment variable
     - NO_COLOR environment variable
     - CLICOLOR_FORCE / CLICOLOR environment variable
     - TERM == "dumb" => NO_COLOR
     - Windows version heuristics
     - CI / TEAMCITY heuristics
     - non-tty -> NO_COLOR
     - COLORTERM / TERM_PROGRAM / TERM heuristics
     - fallback -> NO_COLOR
    """
    if stream is None:
        stream = sys.stdout

    # -1) Check for --no-color and --color
    if "--no-color" in sys.argv:
        return ColorMode.NO_COLOR

    # Until a better strategy developed, return 16 colors mode
    if "--color" in sys.argv:
        return ColorMode.ANSI_16

    # 0) explicit override
    forced = _get_env_force_color("FORCE_COLOR")
    if forced is not None:
        return forced

    # 1) https://no-color.org/
    no_color = os.environ.get("NO_COLOR")
    if no_color is not None and len(no_color) != 0:
        return ColorMode.NO_COLOR

    # 2) https://bixense.com/clicolors/
    cliforce_color = _get_env_force_color("CLICOLOR_FORCE")
    if cliforce_color is not None:
        return cliforce_color

    # isatty check (if stream doesn't have isatty, assume not a tty)
    try:
        is_tty = bool(getattr(stream, "isatty")())
    except Exception:
        is_tty = False

    clicolor = os.environ.get("CLICOLOR")
    if clicolor is not None and len(clicolor) != 0:
        return ColorMode.ANSI_16 if is_tty else ColorMode.NO_COLOR

    # 3) quick checks
    if os.environ.get("TERM", "").lower() == "dumb":
        return ColorMode.NO_COLOR

    # Without a TTY, only CI detection below could still enable color.
    if not is_tty and "CI" not in os.environ and "TEAMCITY_VERSION" not in os.environ:
        return ColorMode.NO_COLOR

    # 4) Windows heuristics
    import platform

    if platform.system() == "Windows":
        if not is_tty:
            return ColorMode.NO_COLOR
        # platform.version() may be something like "10.0.19041"
        try:
            parts = platform.version().split(".")
            if len(parts) >= 3:
                major = int(parts[0])
                build = int(parts[2])
                # Windows 10+ and build numbers that support features
                if major >= 10:
                    if build >= 14931:
                        return ColorMode.TRUE_COLOR
                    if build >= 10586:
                        return ColorMode.EXTENDED_256
        except Exception:
            # If parsing fails, fall back to ANSI as conservative default for Windows.
            pass
        return ColorMode.ANSI_16

    # 5) CI detection
    if "CI" in os.environ:
        # common CI providers that support basic color
        known_ci_vars = [
            "TRAVIS",
            "CIRCLECI",
            "APPVEYOR",
            "GITLAB_CI",
            "GITHUB_ACTIONS",
            "BUILDKITE",
            "DRONE",
        ]
        if (
            any(name in os.environ for name in known_ci_vars)
            or os.environ.get("CI_NAME") == "codeship"
        ):
            return ColorMode.ANSI_16
        # unknown CI - be conservative
        return ColorMode.NO_COLOR

    # 6) TeamCity special-case
    if "TEAMCITY_VERSION" in os.environ:
        import re

        team_city_version = os.environ["TEAMCITY_VERSION"]
        m = re.search(r"^(9\.(0*[1-9]\d*)\.|\d{2,}\.)", team_city_version)
        if m:
            return ColorMode.ANSI_16
        return ColorMode.NO_COLOR

    if not is_tty:
        return ColorMode.NO_COLOR

    # 8) COLORTERM indicating truecolor
    colorterm = os.environ.get("COLORTERM", "").lower()
    if colorterm == "truecolor" or colorterm == "24bit":
        return ColorMode.TRUE_COLOR
    if colorterm == "ansi256":
        return ColorMode.EXTENDED_256
    if colorterm == "ansi":
        return ColorMode.ANSI_16

    # 9) TERM_PROGRAM heuristics (iTerm, Apple Terminal, etc.)
    if "TERM_PROGRAM" in os.environ:
        term_program = os.environ.get("TERM_PROGRAM", "")
        term_program_version_str = os.environ.get("TERM_PROGRAM_VERSION")
        term_program_version = None
        try:
            if term_program_version_str:
                term_program_version = int(term_program_version_str.split(".")[0])
        except Exception:
            # if version parsing fails, fall back to ANSI_16
            return ColorMode.ANSI_16

        if term_program == "iTerm.app":
            if term_program_version is not None:
                return (
                    ColorMode.TRUE_COLOR
                    if term_program_version >= 3
                    else ColorMode.EXTENDED_256
                )
            return ColorMode.ANSI_16
        if term_program == "Apple_Terminal":
            return ColorMode.EXTENDED_256
        return ColorMode.ANSI_16

    # 10) TERM environment checks
    import re

    term = os.environ.get("TERM", "")
    if term and re.search(r"-256(color)?$", term):
        return ColorMode.EXTENDED_256

    # match common terminal names that usually support ANSI basic colors
    if term and re.search(
        r"^(screen|xterm|vt100|vt220|rxvt)|color|ansi|cygwin|linux", term
    ):
        return ColorMode.ANSI_16

    # 11) generic COLORTERM presence -> basic ANSI
    if "COLORTERM" in os.environ:
        return ColorMode.ANSI_16

    # 12) fallback
    return ColorMode.NO_COLOR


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
