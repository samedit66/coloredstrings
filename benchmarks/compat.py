"""Compare the experimental styling subset against pinned reference packages."""

import os
import re
import statistics
import timeit
from importlib import import_module
from io import StringIO
from itertools import cycle
from types import ModuleType

TEXT = "x" * 32


def inputs(name: str, lib: ModuleType) -> dict[str, object]:
    if name == "colorama":
        return {
            f"{part}.{attr}": getattr(getattr(lib, part), attr)
            for part in ("Fore", "Back", "Style")
            for attr in dir(getattr(import_module("colorama"), part))
            if attr.isupper()
        }
    if name == "click":
        cases = {
            str(fg): lib.style("hi", fg, bg="blue", bold=True)
            for fg in ("red", "reset", "bright_blue", None, 0, 255, (22, 33, 44))
        }
        for key in (
            "bold",
            "dim",
            "underline",
            "overline",
            "italic",
            "blink",
            "reverse",
            "strikethrough",
        ):
            for setting in (False, True):
                cases[f"{key}/{setting}"] = lib.style(123, **{key: setting})
        cases["open"] = lib.style("a\nb", "red", reset=False)
        cases["strip"] = lib.unstyle(lib.style("hello", "red"))
        return cases
    if name == "termcolor":
        colors = list(import_module("termcolor").COLORS)
        cases = {
            c: lib.colored("ok", c, "on_" + c, ["bold", "underline"], force_color=True)
            for c in colors
        }
        for attr in import_module("termcolor").ATTRIBUTES:
            cases[attr] = lib.colored(
                "a\nb", (0, 1, 2), (4, 5, 6), [attr], force_color=True
            )
        for flag in (None, True, False):
            cases[f"no_color/{flag}"] = lib.colored(12, "red", no_color=flag)
        out = StringIO()
        lib.cprint("ok", "red", file=out, end="!", force_color=True)
        cases["cprint"] = out.getvalue()
        return cases
    if name == "blessed":
        term = lib.Terminal(force_styling=True)
        cases = {
            k: getattr(term, k)("Я🙂")
            for k in (
                "bold",
                "red",
                "bright_red",
                "underline",
                "on_blue",
                "bold_red",
                "bold_red_on_blue",
                "reverse",
                "italic",
                "blink",
                "dim",
            )
        }
        cases["nested"] = term.red("a" + term.blue("b") + "c")
        cases["plain"] = lib.Terminal(stream=StringIO()).red("plain")
        return cases
    if name == "rich.console":
        cases = {}
        for style in (
            "red",
            "bold red",
            "white on red",
            "italic #ff3333",
            "underline bright_blue",
            "dim",
            "bold underline yellow on blue",
        ):
            for force in (False, True):
                out = StringIO()
                lib.Console(
                    file=out, force_terminal=force, color_system="truecolor"
                ).print("hello", style=style)
                cases[f"{style}/{force}"] = out.getvalue()
        for value in ("", "x\n", "\nx", "x\n\ny", "x\r\ny"):
            out = StringIO()
            lib.Console(file=out, force_terminal=True, color_system="truecolor").print(
                value, style="bold red"
            )
            cases[repr(value)] = out.getvalue()
        return cases
    chalk = lib.chalk
    return {
        "red": chalk.red("x"),
        "bold": chalk.bold("x"),
        "bold red": chalk.bold.red("x"),
        "background": chalk.red.bg_blue("x"),
        "bright": chalk.red_bright("x"),
        "rgb": chalk.rgb(1, 2, 3)("x"),
        "nested": chalk.red("a" + chalk.blue("b") + "c"),
        "lines": chalk.blue("a\nb"),
        "args": chalk.red("x", "y"),
        "empty": chalk.red(""),
        "repeat": chalk.red.red("x"),
    }


def appearance(value: object) -> list[object]:
    """Track only the SGR subset used by the non-identical chalk cases."""
    assert isinstance(value, str)
    state: dict[int, int] = {}
    result: list[object] = []
    for token in re.split(r"(\x1b\[\d+m)", value):
        if not token.startswith("\x1b"):
            if token:
                result.append((token, state.copy()))
            continue
        code = int(token[2:-1])
        if code in (22, 39, 49):
            state.pop(code, None)
        else:
            state[{1: 22, 31: 39, 44: 49}[code]] = code
    result.append(state)
    return result


def timer(name: str, lib: ModuleType) -> timeit.Timer:
    if name == "rich.console":
        out = StringIO()
        console = lib.Console(file=out, force_terminal=True, color_system="truecolor")
        return timeit.Timer(
            'out.seek(0); console.print(s,style="bold red")',
            globals={"out": out, "console": console, "s": TEXT},
        )
    if name == "blessed":
        return timeit.Timer(
            "term.bold_red(s)",
            globals={"term": lib.Terminal(force_styling=True), "s": TEXT},
        )
    expr = {
        "colorama": "lib.Fore.RED + s + lib.Style.RESET_ALL",
        "click": 'lib.style(s,fg="red",bold=True)',
        "termcolor": 'lib.colored(s,"red",attrs=["bold"],force_color=True)',
        "yachalk": "lib.chalk.red.bg_blue(s)",
    }[name]
    return timeit.Timer(expr, globals={"lib": lib, "s": TEXT})


def varying(name: str, lib: ModuleType) -> timeit.Timer:
    colors = cycle([(i // 256, i % 256, 80) for i in range(1024)])
    expr = (
        "lib.style(s,fg=next(colors),bold=True)"
        if name == "click"
        else 'lib.colored(s,next(colors),attrs=["bold"],force_color=True)'
    )
    return timeit.Timer(expr, globals={"lib": lib, "s": TEXT, "colors": colors})


def main() -> None:
    for key in ("NO_COLOR", "ANSI_COLORS_DISABLED"):
        os.environ.pop(key, None)
    os.environ.update(TERM="xterm-256color", FORCE_COLOR="3")
    for name in (
        "colorama",
        "termcolor",
        "click",
        "blessed",
        "rich.console",
        "yachalk",
    ):
        ref = import_module(name)
        adapter = import_module("coloredstrings.compat." + name)
        before, after = inputs(name, ref), inputs(name, adapter)
        assert before.keys() == after.keys()
        diff = [k for k in before if before[k] != after[k]]
        for k in diff:
            print(name, k, repr(before[k]), repr(after[k]))
            assert name == "yachalk" and appearance(before[k]) == appearance(after[k])
        for make in [timer, varying] if name in ("click", "termcolor") else [timer]:
            timers = [make(name, lib) for lib in (ref, adapter)]
            n = 1000 if name == "rich.console" else 30000
            samples: list[list[float]] = [[], []]
            for t in timers:
                t.timeit(100)
            for i in range(11):
                for j in (i % 2, 1 - i % 2):
                    samples[j].append(timers[j].timeit(n) * 1e9 / n)
            print(
                name,
                make.__name__,
                len(before) - len(diff),
                len(before),
                *(round(statistics.median(values), 2) for values in samples),
            )


if __name__ == "__main__":
    main()
