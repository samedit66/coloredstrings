# Styling API experiment

These opt-in adapters target short terminal strings. Keep the original package if you need features outside the tested subset. The normal coloredstrings import loads no adapters.

| Import | Try this | Boundary |
| --- | --- | --- |
| `from coloredstrings.compat.colorama import Fore, Back, Style` | `Fore.RED + text + Style.RESET_ALL` | ANSI constants and `just_fix_windows_console()`. No stream wrapping or ANSI emulation. |
| `from coloredstrings.compat.termcolor import colored, cprint` | `colored(text, "red", attrs=["bold"])` | Common ANSI and RGB calls. Environment detection and invalid inputs need broader testing. |
| `from coloredstrings.compat import click` | `click.style(text, fg="red", bold=True)` | Only style and unstyle. No CLI context or echo. |
| `from coloredstrings.compat.blessed import Terminal` | `Terminal().bold_red(text)` | Basic xterm formatting. No terminfo, input or cursor control. |
| `from coloredstrings.compat.rich.console import Console` | `Console().print(text, style="bold red")` | Short plain strings only. Markup prints literally. No layout, highlighting, wrapping or renderables. |
| `from coloredstrings.compat.yachalk import chalk` | `chalk.red.bg_blue(text)` | Reusable chains, RGB, hex, custom code pairs and four explicit modes. Automatic terminal detection can differ. |

## Reproduce

From the repository root with CPython 3.11, uv and Rust installed, run

```sh
uv run --with-requirements benchmarks/requirements.txt --with yachalk==0.1.8 python benchmarks/compat.py
```

The script checks output before timing each library. It alternates timer order over 11 rounds and reports median nanoseconds per call. Counts on timing lines show byte matches for fixed fixtures. Extended comparisons print separately.

- Click and termcolor each get 3,072 exact RGB checks for foreground, background and both. The varying timer cycles through 1,024 prebuilt RGB tuples with bold text.
- For yachalk 0.1.8, the script compares each character's SGR attributes and the final state starting from a clean terminal. The 201,488 extended cases cover 46 named styles, nested chains, resets, line breaks, RGB, hex and custom codes in four modes. This checks valid inputs with explicit modes. Terminal detection and invalid inputs can differ.

## Reusing styles

```python
from coloredstrings.compat.yachalk import chalk

error = chalk.red
heading = error.bold
print(heading("Error"), error("file missing"))
```

Extending a chain leaves the original style unchanged. Keep the return value when porting code that mutates a yachalk builder. Short named chains are cached on demand. Repeated adjacent styles can share one ANSI sequence. Empty spans retain their codes because they can affect the color of the next character in a nested style.

## Apple M4, CPython 3.11.15

Median ns/call for 32 ASCII characters after warmup. The previous column uses the Rust adapter with mutable yachalk builders. The reference and current adapter ran side by side.

| Workload | Reference | Previous | Current |
| --- | ---: | ---: | ---: |
| yachalk, repeated chain lookup and call | 1,646.4 | 581.6 | 60.7 |
| yachalk, prepared style | 729.2 | 45.4 | 44.4 |
| yachalk, new factory and first call | 1,688.4 | 788.4 | 1,087.9 |
| termcolor, varying RGB | 547.5 | 145.8 | 146.9 |
| Click, varying RGB | 700.3 | 111.5 | 111.4 |
| termcolor, bold red | 259.4 | 120.1 | 118.8 |
| Click, bold red | 241.2 | 85.8 | 87.1 |
| Blessed | 404.8 | 77.5 | 77.0 |
| Rich, plain text to StringIO | 38,829.8 | 204.7 | 200.9 |
| Colorama constants | 43.7 | 37.2 | 36.2 |

All 135 fixed cases passed. The one byte difference is a repeated red style. Across the extended yachalk cases, 6,922 encodings differed with identical character attributes and final state.

Colorama measures ordinary string concatenation on both sides. Rich does extra layout and parsing work that the adapter omits.
