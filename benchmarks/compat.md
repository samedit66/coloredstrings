# Styling API experiment

These opt-in adapters target short terminal strings. Keep the original package if you need features outside the tested subset. The normal coloredstrings import loads no adapters.

| Import | Try this | Boundary |
| --- | --- | --- |
| `from coloredstrings.compat.colorama import Fore, Back, Style` | `Fore.RED + text + Style.RESET_ALL` | Constants only. No stream wrapping or Windows initialization. |
| `from coloredstrings.compat.termcolor import colored, cprint` | `colored(text, "red", attrs=["bold"])` | Common ANSI and RGB calls. Environment detection and invalid inputs need broader testing. |
| `from coloredstrings.compat import click` | `click.style(text, fg="red", bold=True)` | Only style and unstyle. No CLI context or echo. |
| `from coloredstrings.compat.blessed import Terminal` | `Terminal().bold_red(text)` | Basic xterm formatting. No terminfo, input or cursor control. |
| `from coloredstrings.compat.rich.console import Console` | `Console().print(text, style="bold red")` | Short plain strings only. Markup prints literally. No layout, highlighting, wrapping or renderables. |
| `from coloredstrings.compat.yachalk import chalk` | `chalk.red.bg_blue(text)` | Native chains with background and bright aliases. No global mode setters. |

## Reproduce

From the repository root with CPython 3.11, uv and Rust installed, run

```sh
uv run --with-requirements benchmarks/requirements.txt --with yachalk==0.1.8 python benchmarks/compat.py
```

The script compares actual outputs, then alternates the order of the two timers over 11 rounds. Columns are library, workload, exact matches, cases, original ns/call and adapter ns/call. The matching counts describe the fixed fixtures only. The varying workload cycles through 1,024 RGB colors, exceeding the 256-entry prefix caches.

## Apple M4, CPython 3.11.15

Medians for 32 ASCII characters after warmup. Compare within each row. Rich writes to StringIO and does additional work that the prototype omits.

| Library | Exact | Original ns | Adapter ns |
| --- | ---: | ---: | ---: |
| Colorama constants | 38/38 | 75 | 63 |
| termcolor | 29/29 | 263 | 128 |
| Click | 25/25 | 232 | 121 |
| Blessed | 13/13 | 382 | 106 |
| Rich | 19/19 | 37,043 | 750 |
| yachalk | 7/11 | 1,605 | 81 |

The four yachalk differences involve empty text, repeated red, bold red and a background. For these fixtures the same characters have the same styles and the same final state from a clean terminal. Byte equality and behavior inside an existing style are separate concerns.

Varying RGB cost 539 vs 679 ns for termcolor and 684 vs 831 ns for Click. The warm-cache speedups do not generalize to gradients. Colorama measures ordinary string concatenation on both sides. Small timing differences there are not evidence of faster rendering.
