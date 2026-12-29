# Styling guide

[Quick start](../README.md#quick-start) · [Migration](migration.md) · [Native builds](../CONTRIBUTING.md#build-from-source)

## Foreground, background, and emphasis

Start with a color or an attribute. Use `.on` when you want the next color to paint the background.

```python
import coloredstrings as cs

print(cs.red("deleted"))
print(cs.black.on.yellow(" modified "))
print(cs.on.blue.white.bold(" selected "))
```

Foreground and background are independent. In `cs.on.blue.white`, blue goes behind the text and white goes in front. If you set the same part twice, the last color wins.

Calling a style works much like `print`. It converts its arguments to strings and joins them with a space. You get the resulting string back, so you decide where it goes.

```python
from coloredstrings import cyan

issue = cyan("issue", 42, sep="#")
print(f"Changes requested on {issue}")
```

## Choosing a color

| If you have… | Write |
| --- | --- |
| A terminal color | `cs.red`, `cs.bright_red`, `cs.on.red` |
| A palette index | `cs.color256(208)`, `cs.on.color256(235)` |
| An RGB value | `cs.rgb(255, 127, 80)` or `cs.rgb((255, 127, 80))` |
| A hex value | `cs.rgb("#ff7f50")` or `cs.rgb("#fc0")` |
| A named color | `cs.coral` or `cs.rgb("coral")` |

The eight base colors are `black`, `red`, `green`, `yellow`, `blue`, `magenta`, `cyan`, and `white`. Each has a `bright_` variant. Both `gray` and `grey` select `bright_black`.

There’s a reason to keep both `cs.red` and `cs.rgb("red")` around. The first uses the red from the reader’s terminal theme. The second asks for `#ff0000`. Use the former for a conventional error message and the latter when the shade itself matters.

RGB components and palette indices accept integers from `0` to `255` inclusive. An out-of-range value raises `ValueError` when you build the style, even with colors disabled. Floats and booleans raise `TypeError`. An RGB tuple takes exactly three components.

> **Note** Mixing conflicting attributes such as `.underline.double_underline` or `.blink.rapid_blink` has no defined precedence. Their output order may vary between processes. Choose one variant per chain or theme composition.

## Text attributes

| Effect | Names |
| --- | --- |
| Weight and emphasis | `bold`, `dim` (also `faint`, `dark`), `italic` |
| Lines | `underline`, `double_underline`, `overline`, `strike` (also `strikethrough`) |
| Inversion and concealment | `inverse` (also `reverse`), `hidden` (also `concealed`) |
| Other terminal effects | `blink` (also `slow_blink`), `rapid_blink`, `framed`, `encircle` (also `circle`) |

Two helpers are worth calling out. `cs.reset()` emits an ANSI reset when styling is enabled. `cs.visible("● ")` gives you a decorative marker that disappears entirely when colors are off. Terminal support varies for effects such as blink and framing.

## Themes

For a single reusable style, an assignment is enough. When several commands share a palette, `extend()` lets you name styles after what they mean in your application.

```python
import coloredstrings as cs

diff = cs.extend(added=cs.green, removed=cs.red, hunk="#8a72d6")

print(diff.hunk("@@ -1 +1 @@"))
print(diff.removed("- timeout = 3"))
print(diff.added("+ timeout = 10"))
```

The `extensions` mapping is a read-only snapshot. Use `extend()` to create a new theme. Theme entries can be styles, color names, hex strings, or RGB tuples. `extend()` accepts a dictionary as well as keyword arguments. You can still write `diff.bold.added`, and `diff.color_mode(cs.ColorMode.NO_COLOR)` gives you a plain-text version of the whole theme.

> **Note** Theme names matching built-in fields or methods (for example `red` or `rgb`) are inaccessible through attribute lookup. Do not mutate `extensions` or an `extensions=` dictionary after creating a builder. Derived styles may share it.

## Terminal links and plain text

A terminal that supports OSC 8 hyperlinks can make an issue number clickable. The same label can go into a plain-text report.

```python
import coloredstrings as cs

issue = cs.underline.link("https://github.com/samedit66/coloredstrings/issues")("issues")
print(f"Report a bug under {issue}.")
assert cs.strip_ansi(issue) == "issues"
```

## Logging

Attach `ColoredFormatter` to the handler that writes to the terminal. By default it colors the level name. Set `colorize_msg=True` to color the message as well, or `colorize_level=False` to leave the level name alone.

```python
import logging

from coloredstrings.logger import ColoredFormatter

console = logging.StreamHandler()
console.setFormatter(ColoredFormatter("%(levelname)s  %(message)s"))

log = logging.getLogger("backup")
log.addHandler(console)
log.warning("Skipping locked file %s", "index.db")
```

A file handler attached to the same logger receives the original record, including its message template and arguments. By default, `ColoredFormatter` detects color support for `sys.stderr` at construction time, matching the default `logging.StreamHandler()`. For a different destination, pass the handler’s stream explicitly.

```python
import sys

output = logging.StreamHandler(sys.stdout)
output.setFormatter(ColoredFormatter(
    "%(levelname)s  %(message)s",
    stream=output.stream,
))
```

An explicit `mode=` overrides detection. Use separate formatters for different destinations and recreate the formatter if the stream changes.

## Nested styles

Nested styling restores the standalone reset codes emitted by coloredstrings. External strings containing combined resets such as `\x1b[0;1m` or `\x1b[39;1m` can interrupt the outer style. This is not a general-purpose ANSI parser.

## Color detection

By default, coloredstrings checks standard output at import time. For a command-line program, the overrides below take precedence in the order shown.

| Setting | Effect |
| --- | --- |
| `--no-color`, `--color` | Disable styling or select 16 colors. `--no-color` wins if both are present. |
| `FORCE_COLOR` | `0` disables styling, `1` selects 16 colors, `2` selects 256, and `3` selects truecolor. An empty value or `true` selects 16 colors. `false` disables styling. |
| `NO_COLOR` | A nonempty value disables styling. |
| `CLICOLOR_FORCE` | Takes the same values as `FORCE_COLOR`. |
| `CLICOLOR` | A nonempty value selects 16 colors on a terminal and plain text on a redirected stream. |

If you know the destination, you can choose the mode yourself. This is particularly useful when a command writes data to stdout and diagnostics to stderr.

```python
import sys

import coloredstrings as cs

errors = cs.StyleBuilder.for_stream(sys.stderr)
print(errors.red("Permission denied"), file=sys.stderr)
```

> **Note** `for_stream()` detects the mode when the builder is created. Recreate it if the destination changes. Module-level styles still capture stdout's mode at import time. Combining them with later redirection or stderr output can select the wrong mode.

On Windows, the first use of color-enabled module styles enables native ANSI processing on console outputs. Importing coloredstrings alone leaves the console unchanged. `for_stream()` prepares only the selected destination. If Windows rejects the mode change on a detected console, automatic styles fall back to plain text. Files and pipes keep their existing color policy. No Colorama installation or stream wrapping is required.

Use `color_mode()` for a chain or `mode=` for one call. The available modes are `NO_COLOR`, `ANSI_16`, `EXTENDED_256`, and `TRUE_COLOR` on `cs.ColorMode`. For example, a test can assert `cs.red("failed", mode=cs.ColorMode.NO_COLOR) == "failed"` on any machine.

## How the chain works

`cs.red` is a callable `StyleBuilder`. Adding `.bold` creates a new builder. The original is still useful, which matters when two messages share a color but only one of them needs emphasis.

```python
import coloredstrings as cs

filename = cs.cyan
current_file = filename.bold

print(filename("defaults.toml"))
print(current_file("local.toml"))
print(filename("overrides.toml"))
```

The ANSI codes are assembled when you call the style. The builder opens the foreground, background, and attributes around your text, then closes them in reverse order. With nested colors, it restores the outer color after the inner one closes. Across a line break, it closes and reopens the style so a background stays with its line. [StyleBuilder](../src/coloredstrings/style_builder.py) · [ANSI compilation](../crates/core/src/ansi.rs) · [Native rendering](../crates/python/src/lib.rs)

Working on a rendering bug? Include the smallest expression that shows it and the color mode you used. `repr(result)` makes a reset code much easier to spot in an issue. [Report an issue](https://github.com/samedit66/coloredstrings/issues)

### Local checks

With uv, just, Node.js (for Pyright) and Rust with rustfmt and Clippy installed, run `just check`. Use `just test` for Rust and Python tests, `just bench` for both benchmark suites, `just format` to refresh the type stubs and format Python and Rust, and `just hooks` to install optional prek hooks.

Editors can suggest CSS colors on both `cs` and chained styles. Use `cs.rgb("ff8800")` for arbitrary hex values. Names added by `extend()` are resolved at runtime, so the checker cannot catch typos in custom theme keys.
