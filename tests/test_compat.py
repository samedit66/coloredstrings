"""Contract checks that do not require any of the reference packages."""

from io import StringIO

import pytest

from coloredstrings import ColorMode
from coloredstrings.compat import click, termcolor
from coloredstrings.compat.blessed import Terminal
from coloredstrings.compat.colorama import Back, Fore, Style
from coloredstrings.compat.rich.console import Console
from coloredstrings.compat.yachalk import chalk


def test_colorama_constants() -> None:
    assert (
        Fore.RED + Back.LIGHTBLUE_EX + "a" + Style.RESET_ALL
        == "\033[31m\033[104ma\033[0m"
    )


def test_click_flags() -> None:
    value = click.style("A", 18, (1, 2, 3), bold=False, italic=True, reset=False)
    assert value == "\033[38;5;18m\033[48;2;1;2;3m\033[22m\033[3mA"
    assert click.unstyle(value) == "A"
    with pytest.raises(ValueError):
        click.style("A", fg=256)


def test_termcolor_options() -> None:
    out = StringIO()
    termcolor.cprint(
        "Я", "white", "on_red", iter(["bold"]), force_color=True, file=out, end="!"
    )
    assert out.getvalue() == "\033[1;97;41mЯ\033[0m!"
    assert termcolor.colored("x", "red", force_color=True, no_color=True) == "x"
    with pytest.raises(KeyError):
        termcolor.colored("x", "invalid", force_color=True)


def test_terminal(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.delenv("FORCE_COLOR", raising=False)
    t = Terminal(force_styling=True)
    assert t.bold_red_on_blue("a", "b") == "\033[1m\033[31m\033[44mab\033[m"
    assert Terminal(stream=StringIO()).red("plain") == "plain"
    with pytest.raises(AttributeError):
        _ = t.cursor_up


def test_console_output() -> None:
    out = StringIO()
    Console(file=out, force_terminal=True, no_color=False).print("a", style="bold red")
    Console(file=out, force_terminal=False).print("b", style="blue", end="")
    assert out.getvalue() == "\033[1;31ma\033[0m\nb"


def test_chalk_aliases() -> None:
    style = chalk.red.bg_blue
    assert (
        style("hi", mode=ColorMode.TRUE_COLOR) == "\033[31m\033[44mhi\033[39m\033[49m"
    )
    assert style("hi", mode=ColorMode.NO_COLOR) == "hi"


def test_chalk_chains() -> None:
    from coloredstrings.compat.yachalk import ChalkFactory

    c = ChalkFactory()
    saved = c.red
    assert saved.red is saved
    assert saved("") == "\033[31m\033[39m"
    assert c.yellow.red("a" + c.blue("") + "b") == (
        "\033[33m\033[31ma\033[34m\033[39m\033[31m\033[33mb\033[39m\033[39m"
    )
    assert saved.bold("x") == "\033[31m\033[1mx\033[39m\033[22m"
    assert saved("x") == "\033[31mx\033[39m"
    assert c.red("x") == "\033[31mx\033[39m"
    assert (
        c.bold.red("a\r\nb")
        == "\033[1m\033[31ma\033[22m\033[39m\r\n\033[1m\033[31mb\033[22m\033[39m"
    )
    assert c.red("\033[0mx\033[0m") == "\033[31m\033[39m\033[0mx\033[0m\033[31m\033[39m"
    assert c.style(("<em>", "</em>"))("x", 2, sep="/") == "<em>x/2</em>"
    c.disable_all_ansi()
    assert c.red("x") == "x"
    assert c.visible.red("x") == ""
    assert saved("x") == "\033[31mx\033[39m"


def test_rgb_surrogates() -> None:
    assert (
        click.style("\ud800", fg=(0, 128, 255)) == "\033[38;2;0;128;255m\ud800\033[0m"
    )
    assert (
        termcolor.colored("\ud800", on_color=(255, 128, 0), force_color=True)
        == "\033[48;2;255;128;0m\ud800\033[0m"
    )
