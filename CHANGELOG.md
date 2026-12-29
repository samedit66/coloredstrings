# Changelog

## Unreleased

- Ship the Rust renderer in platform wheels for CPython 3.11–3.15 on Linux x86-64, Windows x86-64 and macOS arm64. The universal wheel and source distribution remain pure Python.
- Speed up repeated styles, RGB selection and nested ANSI rendering. Defer metadata initialization to reduce startup time for common styles.
- Keep the existing styling API and automatic Python fallback. Set `COLOREDSTRINGS_PURE_PYTHON=1` before import to opt out of native rendering.

[Earlier releases](https://github.com/samedit66/coloredstrings/releases)
