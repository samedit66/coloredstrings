# Contributing to coloredstrings

Small fixes, examples and reports from different terminals are welcome. Read the [code of conduct](CODE_OF_CONDUCT.md) before participating.

## Report a problem

[Open an issue](https://github.com/samedit66/coloredstrings/issues/new/choose) with a small example and the output of `repr(result)`. For color detection bugs, say whether you wrote to a terminal, a pipe or a file. Include only relevant flags and color settings. Remove secrets and personal data.

Report vulnerabilities [privately](SECURITY.md).

## Make a change

Fork the repository and create a branch from `main`. Use CPython 3.11–3.15, uv, just, Node.js for Pyright and stable Rust with rustfmt and Clippy.

## Build from source

Run these commands from the repository root. Reinstall after editing Rust code to refresh the extension in your development environment.

```sh
uv sync --frozen --reinstall-package coloredstrings
just test
```

The [Rust core](crates/core/src) handles ANSI sequences, colors and UTF-8 rendering. The [CPython bindings](crates/python/src) handle vectorcall, Unicode storage and style state. The [Python package](src/coloredstrings) exposes the public API, terminal detection and logging. The independent Python renderer in `tests/reference.py` is only used for tests.

Edit `crates/core/colors.csv` to change the CSS palette. Cargo builds the lookup table from that file. Run `just format` to regenerate the type hints and the package's static `__all__` list. The generator discovers style exports from `StyleBuilder` transitions and alias properties. The CSV is only needed at build time.

Keep public types for `__init__.py` and `style_builder.py` in the matching `.pyi` files. Python does not load these annotations at runtime. Keep runtime docstrings and the importable aliases `RgbTuple` and `StyleExtension` in Python. Run `just check` to verify package exports, builder parameters and type completeness.

To check the installable source archive, run `uv build --no-sources`. This builds the wheel from the sdist. Use `bash scripts/test-wheels.sh --prebuilt` in a fresh environment to test the installed wheel.

Add a regression test for bug fixes. You can force a color mode in a test so it works without a terminal.

```python
import coloredstrings as cs

assert cs.red("error", mode=cs.ColorMode.ANSI_16) == "\x1b[31merror\x1b[39m"
```

## Open a pull request

Run `just format` and `just check`. The latter checks formatting, types, generated files and both test suites. Use [just bench](benchmarks/README.md) for performance changes.

Describe the user-visible change and how you tested it. For speed improvements, include the command, Python version, platform and before-and-after measurements for the same workload.
