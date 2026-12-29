<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="media/header-dark.png">
    <img src="media/header.png" width="100%" alt="coloredstrings — Python terminal styling powered by Rust. 18 ns per call with a saved style on 32 ASCII characters on Apple M4. 16 million colors. Zero runtime dependencies.">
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
- **Install once.** Prebuilt wheels include the Rust core. No runtime packages required.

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

🔥 **18 ns per call in Python.** Save `error = cs.red.bold` once and call `error(text)`. On 32 ASCII characters, coloredstrings was the fastest of seven libraries we tested.

![Python benchmark for bold red text. A saved style takes 18.1 ns for 32 characters and 41.5 ns for 1,024.](media/benchmark.svg)

<details>
<summary>Python timings</summary>

| Library | 32 characters | 1,024 characters |
| --- | ---: | ---: |
| **coloredstrings** | **18.1 ns** | **41.5 ns** |
| Colorama | 26.2 ns | 84.7 ns |
| Rich | 79.2 ns | 96.4 ns |
| Click | 239.9 ns | 276.7 ns |
| termcolor | 254.4 ns | 302.2 ns |
| Blessed | 383.9 ns | 889.2 ns |
| colored | 1,084.0 ns | 1,107.8 ns |

</details>

**Inside the Rust core**, styling 32 bytes of red text took **19.71 ns** with a new `String` and **2.74 ns** with a reusable buffer.

![Rust benchmark for red text. The next fastest approach, cached anstyle, takes 23.29 ns with a new String and 6.43 ns with a reused buffer.](media/benchmark-rust.svg)

<details>
<summary>Rust timings</summary>

| Crate | New String | Reused buffer |
| --- | ---: | ---: |
| **coloredstrings** | **19.71 ns** | **2.74 ns** |
| anstyle (cached) | 23.29 ns | 6.43 ns |
| owo-colors | 79.67 ns | 15.47 ns |
| nu-ansi-term | 98.10 ns | 23.83 ns |
| anstyle | 101.08 ns | 21.51 ns |
| colored | 203.50 ns | 117.32 ns |

</details>

Apple M4 · Release builds · Median time per call · No terminal I/O · [Run both benchmarks ↗](benchmarks/README.md)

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

This experimental branch requires the Rust extension. The wheel matrix targets CPython 3.11–3.15 on Linux x86-64 and ARM64 (glibc 2.28+), macOS Apple silicon and Windows x86-64. Source installs require a Rust toolchain.

[Build from source](native/README.md) · [Changelog](CHANGELOG.md) · [Apache 2.0 license](LICENSE)
