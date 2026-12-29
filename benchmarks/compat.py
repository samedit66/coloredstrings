"""Compare the experimental styling subset against pinned reference packages."""

import os
import re
import statistics
import timeit
from importlib import import_module
from io import StringIO
from itertools import cycle
from random import Random
from types import ModuleType

TEXT = "x" * 32
COLORS = [(i // 256, i % 256, 80) for i in range(1024)]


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


def verify_rgb(name: str, ref: ModuleType, adapter: ModuleType) -> None:
    for color in COLORS:
        for fg, bg in ((color, None), (None, color), (color, color[::-1])):
            if name == "click":
                expected = ref.style(TEXT, fg=fg, bg=bg, bold=True)
                actual = adapter.style(TEXT, fg=fg, bg=bg, bold=True)
            else:
                expected = ref.colored(TEXT, fg, bg, attrs=["bold"], force_color=True)
                actual = adapter.colored(TEXT, fg, bg, attrs=["bold"], force_color=True)
            assert expected == actual, (name, fg, bg, expected, actual)
    print(name, "RGB matches", 3 * len(COLORS))


SGR = re.compile(r"\033\[([0-9;]*)m")
OFF = {
    22: (1, 2),
    23: (3,),
    24: (4,),
    27: (7,),
    28: (8,),
    29: (9,),
    55: (53,),
    39: (38,),
    49: (48,),
}


def appearance(text: str) -> list[tuple[str, dict[int, tuple[int, ...]]]]:
    """Record each character's attributes and final SGR state from a clean terminal."""
    state: dict[int, tuple[int, ...]] = {}
    result = []
    parts = SGR.split(text)
    for index, part in enumerate(parts):
        if index % 2 == 0:
            assert "\033" not in part, repr(part)
            result.extend((char, state.copy()) for char in part)
            continue
        codes = iter(int(c or 0) for c in part.split(";"))
        for code in codes:
            if code == 0:
                state.clear()
            elif code in OFF:
                for key in OFF[code]:
                    state.pop(key, None)
            elif code in (1, 2, 3, 4, 7, 8, 9, 53):
                state[code] = ()
            elif 30 <= code <= 37 or 90 <= code <= 97:
                state[38] = (code,)
            elif 40 <= code <= 47 or 100 <= code <= 107:
                state[48] = (code,)
            elif code in (38, 48):
                kind = next(codes)
                assert kind in (2, 5)
                state[code] = (
                    kind,
                    *(next(codes) for _ in range(3 if kind == 2 else 1)),
                )
            else:
                raise ValueError(f"Unexpected SGR {code}")
    result.append(("", state))
    return result


def verify_chalk(ref: ModuleType, adapter: ModuleType) -> None:
    names = [
        k
        for k in dir(ref.chalk)
        if not k.startswith("_")
        and isinstance(getattr(ref.chalk, k), type(ref.chalk.red))
    ]
    assert len(names) == 46
    cases = (
        "",
        "x",
        "\n",
        "a\r\n\n",
        "\ud800\r\n🔴",
        "\033[39m",
        "\033[0m\033[0m",
        "\033[39m\033[49m\033[22m\033[0m",
        "\033[0m\n\033[0m",
        "\033[22m",
        "\033[0mtest",
        "x\033[0m\033[0m\033[0my",
        "\033[0mx\033[0m",
        "\033[0mx\033[0my\033[0mz\033[0m",
    )
    rng = Random(137)
    chains = [[k] for k in names] + [
        rng.choices(names, k=rng.randint(1, 5)) for _ in range(1500)
    ]
    colors = [(i, i, i) for i in range(256)] + [
        tuple(rng.choices(range(256), k=3)) for _ in range(6000)
    ]
    count = 0
    different = 0

    def compare(expected: str, actual: str) -> None:
        nonlocal count, different
        assert appearance(expected) == appearance(actual), (mode, expected, actual)
        count += 1
        different += expected != actual

    for mode in ref.ColorMode:
        old = ref.ChalkFactory(mode)
        new = adapter.ChalkFactory(adapter.ColorMode(mode.value))
        nested = (
            "a" + old.blue.bold("b") + "c",
            "a" + old.bg_rgb(50, 90, 120)("b\nc") + "d",
            "x\033[39my\033[49mz\033[22mw",
        )
        for chain in chains:
            a, b = old, new
            for key in chain:
                a, b = getattr(a, key), getattr(b, key)
            for value in (*cases, *nested):
                compare(a(value), b(value))
            compare(
                old.green.italic("a" + a("x") + "b"),
                new.green.italic("a" + b("x") + "b"),
            )
        for _ in range(5000):
            outer_old, outer_new = old, new
            inner_old, inner_new = old, new
            for key in rng.choices(names, k=3):
                outer_old, outer_new = getattr(outer_old, key), getattr(outer_new, key)
            for key in rng.choices(names, k=3):
                inner_old, inner_new = getattr(inner_old, key), getattr(inner_new, key)
            for content in ("", "x"):
                compare(
                    outer_old("a" + inner_old(content) + "b"),
                    outer_new("a" + inner_new(content) + "b"),
                )
        for rgb in colors:
            for method in ("rgb", "bg_rgb"):
                expected = getattr(old, method)(*rgb)("x")
                actual = getattr(new, method)(*rgb)("x")
                compare(expected, actual)
        for code in (ref.types.Code("<em>", "</em>"), ref.ansi.Ansi16Code(31, 39)):
            a, b = old.style(code), new.style(code)
            a, b = a.bold, b.bold
            for value in cases:
                compare(a(value), b(value))
        for color in ("#fc0", "6ae", "#ff00d2", "01A2B3"):
            compare(
                old.hex(color).bg_hex(color)("x"), new.hex(color).bg_hex(color)("x")
            )
    print("yachalk visual matches", count, "different encodings", different)


def fresh_factory(name: str, lib: ModuleType) -> timeit.Timer:
    return timeit.Timer(
        "lib.ChalkFactory().red.bg_blue(s)", globals={"lib": lib, "s": TEXT}
    )


def prepared(name: str, lib: ModuleType) -> timeit.Timer:
    return timeit.Timer("style(s)", globals={"style": lib.chalk.red.bg_blue, "s": TEXT})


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
    colors = cycle(COLORS)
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
        if name == "yachalk":
            for key in diff:
                assert appearance(str(before[key])) == appearance(str(after[key]))
        else:
            assert not diff
        workloads = [timer]
        if name in ("click", "termcolor"):
            verify_rgb(name, ref, adapter)
            workloads.append(varying)
        if name == "yachalk":
            verify_chalk(ref, adapter)
            workloads.extend((prepared, fresh_factory))
        for make in workloads:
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
