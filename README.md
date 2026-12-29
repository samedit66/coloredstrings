<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/samedit66/coloredstrings/main/media/header-dark.png">
    <img src="https://raw.githubusercontent.com/samedit66/coloredstrings/main/media/header.png" width="100%" alt="coloredstrings — Python terminal styling powered by Rust. 18 ns per call with a saved style on 32 ASCII characters on Apple M4. 16 million colors. Zero runtime dependencies.">
  </picture>
</h1>

<h2 align="center">Good design shouldn't cost you speed.</h2>
<p align="center">Expressive Python syntax with the performance of native Rust.</p>

<p align="center">
  <a href="https://pypi.org/project/coloredstrings/"><img src="https://img.shields.io/pypi/v/coloredstrings?logo=pypi&amp;logoColor=white" alt="PyPI version"></a>
  <a href="https://pepy.tech/projects/coloredstrings"><img src="https://static.pepy.tech/badge/coloredstrings" alt="PyPI downloads"></a>
  <a href="https://pypi.org/project/coloredstrings/"><img src="https://img.shields.io/pypi/pyversions/coloredstrings?logo=python&amp;logoColor=white" alt="Python versions"></a>
  <a href="#powered-by-rust"><img src="https://img.shields.io/badge/powered_by-Rust-f46b39?logo=rust" alt="Powered by Rust"></a>
  <a href="https://github.com/samedit66/coloredstrings/actions/workflows/ci-and-publish.yml"><img src="https://github.com/samedit66/coloredstrings/actions/workflows/ci-and-publish.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/samedit66/coloredstrings/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-Apache_2.0-8064eb" alt="Apache 2.0"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#benchmarks">Benchmarks</a> ·
  <a href="#already-using-another-library">Migration</a> ·
  <a href="#colors">Colors</a> ·
  <a href="#styles">Styles</a> ·
  <a href="https://github.com/samedit66/coloredstrings/blob/main/docs/guide.md">Guide</a>
</p>

```python
import coloredstrings as cs

print(cs.green("PASS"), "test_read_config")
print(cs.white.on.red.bold(" FAIL "), "test_missing_key")
print(cs.dim(f"  expected {cs.yellow('port')} in server.toml"))
```

![Terminal showing a green PASS, a white FAIL on red and a yellow port inside a dim message](https://raw.githubusercontent.com/samedit66/coloredstrings/main/media/preview.gif)

- ⚡ **Blazing fast.** Rust-powered rendering took first place in both [benchmarks](#benchmarks).
- **Typed everywhere.** 100% type completeness, with autocomplete as you chain styles.
- **148 named colors.** From `coral` to `midnightblue`, plus hex, RGB and the 256-color palette.
- **Nest freely.** Mix colors, backgrounds and attributes. The outer style resumes when the inner one ends.
- **Make it yours.** Give your favorite styles names and build a theme with `cs.extend()`.
- **Terminal aware.** Colors adapt to your terminal and switch off when you pipe output to a file.
- **Switch in seconds.** [Six familiar styling APIs](#already-using-another-library) come with coloredstrings.
- **Native Windows support.** [Enable ANSI automatically](https://github.com/samedit66/coloredstrings/blob/main/docs/guide.md#color-detection) on modern Windows consoles without Colorama or stream wrappers.
- **Zero runtime dependencies.** Prebuilt wheels include the Rust core.

## Quick start

```sh
uv add coloredstrings
```

Prefer pip? Run `pip install coloredstrings`.

**Want the latest features?** Install the development version directly from `main`.

```sh
uv add git+https://github.com/samedit66/coloredstrings.git@main
```

Building from source requires [Rust](https://rustup.rs/).

```python
import coloredstrings as cs

added = cs.green.bold
removed = cs.red.bold

print(f"{added('+42')} {removed('-7')}  src/main.py")
```

Preview colors and styles in your terminal.

```sh
uv run python -m coloredstrings
```

[Read the guide ↗](https://github.com/samedit66/coloredstrings/blob/main/docs/guide.md)

## Benchmarks

<!-- benchmarks -->
🔥 **18 ns to turn 32 characters bold red.** With `error = cs.red.bold` saved, Python took **41.8 ns** for 1,024 ASCII characters.

![Bold red text in Python. A saved style takes 18.1 ns for 32 characters and 41.8 ns for 1,024.](https://raw.githubusercontent.com/samedit66/coloredstrings/main/media/benchmark.svg)

<details>
<summary>Python timings</summary>

| Library | 32 characters | 1,024 characters |
| --- | ---: | ---: |
| **coloredstrings** | **18.1 ns** | **41.8 ns** |
| Colorama | 26.2 ns | 69.2 ns |
| Rich | 65.3 ns | 87.7 ns |
| Click | 233.8 ns | 266.2 ns |
| termcolor | 253.7 ns | 297.6 ns |
| Blessed | 381.2 ns | 730.6 ns |
| colored | 1,056.1 ns | 1,082.6 ns |

</details>

**Rust hits 2.04 ns** with a reusable buffer. Returning a fresh `String` took **17.79 ns** for the same 32 bytes in red.

![Rust benchmark for red text. New String in 17.79 ns, reused buffer in 2.04 ns.](https://raw.githubusercontent.com/samedit66/coloredstrings/main/media/benchmark-rust.svg)

<details>
<summary>Rust timings</summary>

| Crate | New String | Reused buffer |
| --- | ---: | ---: |
| **coloredstrings** | **17.79 ns** | **2.04 ns** |
| anstyle (cached) | 23.74 ns | 6.39 ns |
| owo-colors | 79.34 ns | 9.93 ns |
| nu-ansi-term | 99.04 ns | 26.02 ns |
| anstyle | 101.94 ns | 21.27 ns |
| colored | 207.66 ns | 117.88 ns |

</details>
<!-- /benchmarks -->

Apple M4 · Release builds · Median time per call · No terminal I/O · [Run both benchmarks ↗](https://github.com/samedit66/coloredstrings/blob/main/benchmarks/README.md)

## Already using another library?

**Change your import. Keep your syntax. Get Rust performance.**

```diff
- from yachalk import chalk
+ from coloredstrings.compat.yachalk import chalk

  print(chalk.green.bold("Build succeeded"))
```

**27× faster than yachalk** for repeated calls to `chalk.red.bg_blue(text)` with 32 ASCII characters on Apple M4. [See the benchmark ↗](https://github.com/samedit66/coloredstrings/blob/main/benchmarks/compat.md)

| Coming from | Your new import |
| --- | --- |
| Colorama | `from coloredstrings.compat.colorama import Fore, Back, Style` |
| termcolor | `from coloredstrings.compat.termcolor import colored, cprint` |
| Click | `from coloredstrings.compat import click` |
| yachalk | `from coloredstrings.compat.yachalk import chalk` |
| Blessed | `from coloredstrings.compat.blessed import Terminal` |
| Rich | `from coloredstrings.compat.rich.console import Console` |

All six experimental adapters ship with the standard install. They cover common styling calls. Check the [migration guide](https://github.com/samedit66/coloredstrings/blob/main/docs/migration.md) for supported features and differences.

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

### Back to blue

```python
print(cs.blue(f"Hello {cs.red.bold('world')} and back to blue!"))
```

### Build your own theme

```python
theme = cs.extend(success=cs.green.bold, warning="coral", error=cs.white.on.red.bold)

print(theme.success("Deployed"))
print(theme.error(" Failed "))
```

[Logging](https://github.com/samedit66/coloredstrings/blob/main/docs/guide.md#logging) · [Terminal links](https://github.com/samedit66/coloredstrings/blob/main/docs/guide.md#terminal-links-and-plain-text) · [Color detection and environment variables](https://github.com/samedit66/coloredstrings/blob/main/docs/guide.md#color-detection) · [Migration guide](https://github.com/samedit66/coloredstrings/blob/main/docs/migration.md)

## Powered by Rust

The Rust build targets CPython 3.11–3.15 on Linux x86-64 and ARM64 (glibc 2.28+), macOS Apple silicon and Windows x86-64. Source installs require a Rust toolchain.

[Build from source](https://github.com/samedit66/coloredstrings/blob/main/CONTRIBUTING.md#build-from-source) · [Changelog](https://github.com/samedit66/coloredstrings/blob/main/CHANGELOG.md) · [Apache 2.0 license](https://github.com/samedit66/coloredstrings/blob/main/LICENSE)
