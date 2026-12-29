# Migrating to coloredstrings

## Keep your styling calls

```sh
uv add coloredstrings
```

The standard package includes all six experimental adapters. No extras or original libraries are required for these examples. Start with one import and keep the original library wherever you use features beyond styling.

### yachalk

```python
from coloredstrings.compat.yachalk import chalk

error = chalk.red
heading = error.bold
print(heading("Error"), error("file missing"))
```

Keep the result when extending a chain. Here, `heading` is bold and `error` stays plain red. If your code relied on mutation, change `error.bold` to `error = error.bold`.

Named styles, RGB, hex, custom code pairs and four color modes are available. Repeated styles can produce fewer ANSI codes. Automatic color detection can also differ. For predictable snapshots, select a mode explicitly with `ChalkFactory(ColorMode.FullTrueColor)` from the same module.

### Colorama

If you use Colorama for ANSI constants and Windows console setup, replace the import and remove Colorama from your dependencies.

```python
from coloredstrings.compat.colorama import Back, Fore, Style, just_fix_windows_console

just_fix_windows_console()
print(Fore.WHITE + Back.RED + " FAIL " + Style.RESET_ALL)
```

Call `just_fix_windows_console()` at startup when using raw ANSI constants. It enables native ANSI processing for Windows console outputs, leaves redirected streams alone and is safe to repeat on any platform. The [native styles](guide.md#color-detection) handle setup automatically.

The adapter does not implement `init(autoreset=True)`, wrap streams or emulate ANSI on legacy Windows consoles. Use `Style.RESET_ALL` to reset raw styles explicitly.

### termcolor

```python
from coloredstrings.compat.termcolor import colored, cprint

print(colored("ready", "green", attrs=["bold"]))
cprint("retrying", (255, 127, 80))
```

Use named colors, RGB tuples, backgrounds and attributes. Set `force_color=True` to preserve ANSI in redirected output or `no_color=True` for plain text.

### Click

```python
from coloredstrings.compat import click

message = click.style("saved", fg="green", bold=True)
print(message)
assert click.unstyle(message) == "saved"
```

The adapter provides `style` and `unstyle`. If you also use Click commands, decorators or `echo`, keep `import click` and import the adapter as `from coloredstrings.compat import click as colors`. Call `colors.style(...)` for styling.

### Blessed

```python
from coloredstrings.compat.blessed import Terminal

term = Terminal()
print(term.bold_red_on_blue("offline"))
```

Basic xterm formatting is available. Keep Blessed for terminfo, keyboard input and cursor movement.

### Rich

```python
from coloredstrings.compat.rich.console import Console

console = Console()
console.print("Build failed", style="bold red")
```

Pass plain strings and a simple `style`. Markup such as `[bold]text[/bold]` prints literally. Keep Rich for highlighting, wrapping, tables and other renderables.

[Compare adapter performance and output](../benchmarks/compat.md)

## Switch to the native API

Use `import coloredstrings as cs` to try these examples. Each line produces a white `FAIL` label on a red background.

| Library | What you’d write |
| --- | --- |
| **coloredstrings** | `cs.white.on.red(" FAIL ")` |
| [ansis](https://github.com/webdiscus/ansis#usage) · JavaScript | ``white.bgRed` FAIL ` `` |
| [yachalk](https://github.com/bluenote10/yachalk#usage) · Python | `chalk.white.bg_red(" FAIL ")` |
| [termcolor](https://github.com/termcolor/termcolor#example) · Python | `colored(" FAIL ", "white", "on_red")` |
| [Colorama](https://github.com/tartley/colorama#colored-output) · Python | `Fore.WHITE + Back.RED + " FAIL " + Style.RESET_ALL` |
| [Rich](https://github.com/Textualize/rich#using-the-console) · Python | `console.print(" FAIL ", style="white on red")` |

If you use **ansis** or **yachalk**, chains and nested expressions will feel familiar. The spelling to remember here is `.on`. It works with `.red`, `.color256(208)`, and `.rgb("#ff7f50")` alike. **termcolor** also accepts RGB tuples. In coloredstrings you can give that RGB style a name, add `.bold` where needed, and use it throughout a command.

### From Colorama

Replace manual resets with a call. The style closes automatically, so you can embed the result in a longer message.

```python
import coloredstrings as cs

failure = cs.white.on.red.bold
print(f"{failure(' FAIL ')} test_login")
```

### From Rich or termcolor

A style returns a string. Pass it to `print()`, interpolate it in a message, or return it from a function. For a terminal theme color use `cs.red`. For a specific shade use `cs.rgb("#ff4040")`.

See the [styling guide](guide.md) for logging, links and color detection.
