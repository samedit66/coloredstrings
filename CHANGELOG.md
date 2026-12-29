# Changelog

## Unreleased

- Build native wheels and the source distribution with maturin. Source installations require Rust.
- Speed up repeated styles, RGB selection and nested ANSI rendering. Defer metadata initialization to reduce startup time for common styles.
- Replace dataclass builders and the Python-only backend with native style state. Type overloads are available in stubs.

[Earlier releases](https://github.com/samedit66/coloredstrings/releases)
