"""Compare installed coloredstrings with six terminal styling libraries."""

import csv
import os
import random
import statistics
import timeit

os.environ.pop("NO_COLOR", None)
os.environ.update(TERM="xterm-256color", FORCE_COLOR="1")
import blessed
import click as click
import colored
import termcolor as termcolor
from colorama import Fore, Style
from rich.color import ColorSystem
from rich.style import Style as RichStyle

import coloredstrings as cs
from coloredstrings._native import StyleBase

assert issubclass(cs.StyleBuilder, StyleBase)
term = blessed.Terminal(force_styling=True)
standard = ColorSystem.STANDARD
base = cs.StyleBuilder(mode=cs.ColorMode.ANSI_16)
cached_cs = base.red.bold
cached_blessed = term.bold_red
cached_rich = RichStyle(color="red", bold=True)
cached_colored = colored.fore("red") + colored.style("bold")
prefix = Fore.RED + Style.BRIGHT
reset = Style.RESET_ALL
attrs = ["bold"]

# Use native expressions without a Python wrapper in the timed loop.
# Click and termcolor only accept options, no compiled style object.
cases = {
    "coloredstrings": ("cs.red(s)", "cached_cs(s)", "base.red.bold(s)"),
    "Colorama": (
        "Fore.RED + s + Style.RESET_ALL",
        "prefix + s + reset",
        "Fore.RED + Style.BRIGHT + s + Style.RESET_ALL",
    ),
    "Blessed": ("term.red(s)", "cached_blessed(s)", "term.bold_red(s)"),
    "Rich": (
        'RichStyle(color="red").render(s, color_system=standard)',
        "cached_rich.render(s, color_system=standard)",
        'RichStyle(color="red", bold=True).render(s, color_system=standard)',
    ),
    "colored": (
        'colored.stylize(s, colored.fore("red"))',
        "colored.stylize(s, cached_colored)",
        'colored.stylize(s, colored.fore("red") + colored.style("bold"))',
    ),
    "Click": (
        'click.style(s, fg="red")',
        'click.style(s, fg="red", bold=True)',
        'click.style(s, fg="red", bold=True)',
    ),
    "termcolor": (
        'termcolor.colored(s, "red", force_color=True)',
        'termcolor.colored(s, "red", attrs=attrs, force_color=True)',
        'termcolor.colored(s, "red", attrs=["bold"], force_color=True)',
    ),
}
jobs = {}
for size in (32, 1024):
    s = ("ERROR: file not found (code 42)." * 40)[:size]
    for name, expressions in cases.items():
        for i, expr in enumerate(expressions):
            result = eval(expr)
            before, after = result.split(s)
            assert cs.strip_ansi(result) == s and "\x1b[" in before and "\x1b[" in after
            assert "31m" in before or "38;5;1m" in before
            assert bool(i) == ("\x1b[1m" in before or "\x1b[1;" in before)
            key = (size, ("red", "bold_red_reused", "bold_red_inline")[i], name)
            timer = timeit.Timer(expr, globals=globals().copy())
            timer.timeit(500)
            n = max(100, round(0.025 * 2000 / timer.timeit(2000)))
            jobs[key] = (timer, n, [])
# Same embedded SGR reset for each library. Report whether the outer
# color and bold attribute are restored before the remainder.
s = "left \x1b[34mblue\x1b[0m right"
for name, expressions in cases.items():
    expr = expressions[1]
    result = eval(expr)
    assert cs.strip_ansi(result) == "left blue right"
    print(name, repr(result))
    timer = timeit.Timer(expr, globals=globals().copy())
    timer.timeit(500)
    n = max(100, round(0.025 * 2000 / timer.timeit(2000)))
    jobs[len(s), "nested", name] = (timer, n, [])
rng = random.Random(42)
keys = list(jobs)
for _ in range(11):
    rng.shuffle(keys)
    for k in keys:
        timer, n, samples = jobs[k]
        samples.append(timer.timeit(n) * 1e9 / n)
with open("benchmark.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(
        ["chars", "case", "library", "calls_per_round", "median_ns", "q1_ns", "q3_ns"]
        + [f"round_{i}_ns" for i in range(1, 12)]
    )
    for k, (_, n, samples) in jobs.items():
        q1, median, q3 = statistics.quantiles(samples, n=4, method="inclusive")
        writer.writerow([*k, n, median, q1, q3, *samples])
        print(*k, round(median), round((q3 - q1) / median * 100))
