# Contributing to coloredstrings

Small fixes, examples and reports from different terminals are welcome. Read the [code of conduct](CODE_OF_CONDUCT.md) before participating.

## Report a problem

[Open an issue](https://github.com/samedit66/coloredstrings/issues/new/choose) with a small example and the output of `repr(result)`. For color detection bugs, say whether you wrote to a terminal, a pipe or a file. Include only relevant flags and color settings. Remove secrets and personal data.

Report vulnerabilities [privately](SECURITY.md).

## Make a change

Fork the repository and create a branch from `main`. Use Python 3.11 or newer and uv. From the repository root, run

```sh
uv sync --frozen
uv run --frozen pytest -q
```

Add a regression test for bug fixes. You can force a color mode in a test so it works without a terminal.

```python
import coloredstrings as cs

assert cs.red("error", mode=cs.ColorMode.ANSI_16) == "\x1b[31merror\x1b[39m"
```

## Open a pull request

Run `make check` or use the individual commands below.

```sh
uv run --frozen ruff check .
uv run --frozen ruff format --check .
uv check --frozen
uv run --frozen pytest -q
```

Describe the user-visible change and how you tested it. For speed improvements, include the command, Python version, platform and before-and-after measurements for the same workload.
