<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="media/header-dark.png">
    <img src="media/header.png" width="100%" alt="coloredstrings — Python terminal styling. Rust preview. 21 nanoseconds per saved style on 32 characters on Apple M4. 16 million colors. Zero dependencies.">
  </picture>
</h1>

<p align="center">
  <a href="https://pypi.org/project/coloredstrings/"><img src="https://img.shields.io/pypi/v/coloredstrings?logo=pypi&amp;logoColor=white" alt="PyPI version"></a>
  <a href="https://pepy.tech/projects/coloredstrings"><img src="https://static.pepy.tech/badge/coloredstrings" alt="PyPI downloads"></a>
  <a href="https://pypi.org/project/coloredstrings/"><img src="https://img.shields.io/pypi/pyversions/coloredstrings?logo=python&amp;logoColor=white" alt="Python versions"></a>
  <a href="#powered-by-rust"><img src="https://img.shields.io/badge/powered_by-Rust-f46b39?logo=rust" alt="Powered by Rust"></a>
  <a href="https://github.com/samedit66/coloredstrings/actions/workflows/ci-and-publish.yml"><img src="https://github.com/samedit66/coloredstrings/actions/workflows/ci-and-publish.yml/badge.svg" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache_2.0-8064eb" alt="Apache 2.0"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#benchmarks">Benchmarks</a> ·
  <a href="#colors">Colors</a> ·
  <a href="#styles">Styles</a> ·
  <a href="docs/guide.md">Guide</a>
</p>

```python
import coloredstrings as cs

print(cs.green("PASS"), "test_read_config")
print(cs.white.on.red.bold(" FAIL "), "test_missing_key")
print(cs.dim(f"  expected {cs.yellow('port')} in server.toml"))
```

![Terminal showing a green PASS, a white FAIL on red and a yellow port inside a dim message](media/preview.gif)

## Why coloredstrings?

- **Chain styles.** Pick a color, add a background with `.on`, then make it bold.
- **Nest freely.** The outer style picks up where the inner one ends.
- **Keep your logs clean.** Get ANSI colors in the terminal and plain text in redirected output.
- **Install once.** Rust on supported platforms, pure Python everywhere else. No compiler required.

## Quick start

```sh
pip install coloredstrings
```

Using uv? Run `uv add coloredstrings`. Try `python -m coloredstrings` to see your terminal’s palette.

```python
import coloredstrings as cs

success = cs.green.bold
warning = cs.yellow
error = cs.red.bold

print(success("Build complete"))
print(warning("Low disk space"))
print(error("Connection failed"))
```

## Benchmarks

🔥 **Fastest of seven libraries in our red text benchmark.** Calling `cs.red(text)` took **31 ns**. Reusing `error = cs.red.bold` took **21 ns** per call.

![Median time to color text red. coloredstrings leads at 31 ns for 32 characters and 53 ns for 1,024 characters.](media/benchmark.svg)

<details>
<summary>View all timings as a table</summary>

| Library | 32 characters | 1,024 characters |
| --- | ---: | ---: |
| **coloredstrings** | **31 ns** | **53 ns** |
| Colorama | 39 ns | 108 ns |
| Click | 190 ns | 216 ns |
| termcolor | 193 ns | 235 ns |
| Blessed | 389 ns | 694 ns |
| Rich | 764 ns | 801 ns |
| colored | 1,979 ns | 2,023 ns |

</details>

Apple M4 · CPython 3.11.15 · Native build · Median of 11 rounds, excluding imports and terminal I/O · [Run the benchmarks ↗](benchmarks/README.md)

## Colors

```python
cs.red("Terminal red")
cs.bright_blue("Bright blue")
cs.color256(208)("Palette index")
cs.rgb(255, 127, 80)("RGB")
cs.rgb("#ff7f50")("Hex")
cs.rgb("coral")("Named color")
```

## Styles

```python
cs.bold("Bold")
cs.italic("Italic")
cs.underline("Underline")
cs.red.bold.underline("All three at once")
cs.white.on.blue.bold(" Selected ")
```

### Nesting that just works

```python
print(cs.blue(f"Hello {cs.red.bold('world')} and back to blue!"))
```

![Hello in blue, world in bold red, then the rest of the sentence in blue](media/nesting.svg)

### Build your own theme

```python
theme = cs.extend(success=cs.green.bold, warning="coral", error=cs.white.on.red.bold)

print(theme.success("Deployed"))
print(theme.error(" Failed "))
```

[Logging](docs/guide.md#logging) · [Terminal links](docs/guide.md#terminal-links-and-plain-text) · [Color detection and environment variables](docs/guide.md#color-detection) · [Migration guide](docs/migration.md)

## Powered by Rust

The upcoming release bundles the Rust renderer with the standard install on CPython 3.11–3.15. Both renderers use the same Python API.

| Platform | Default renderer |
| --- | --- |
| Linux x86-64 (glibc 2.28+) | Rust |
| macOS on Apple silicon | Rust |
| Windows x86-64 | Rust |
| Other platforms and source installs | Python |

If the extension cannot load, coloredstrings falls back to Python automatically. Set `COLOREDSTRINGS_PURE_PYTHON=1` before import to force Python.

[Build from source](native/README.md) · [Changelog](CHANGELOG.md) · [Apache 2.0 license](LICENSE)
