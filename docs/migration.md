# Migrating to coloredstrings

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

## From Colorama

Replace manual resets with a call. The style closes automatically, so you can embed the result in a longer message.

```python
import coloredstrings as cs

failure = cs.white.on.red.bold
print(f"{failure(' FAIL ')} test_login")
```

## From Rich or termcolor

A style returns a string. Pass it to `print()`, interpolate it in a message, or return it from a function. For a terminal theme color use `cs.red`. For a specific shade use `cs.rgb("#ff4040")`.

See the [styling guide](guide.md) for logging, links and color detection.
