# Changelog

## 5.0.0

coloredstrings now renders styles in Rust. Python calls still return ordinary `str` values, with zero runtime dependencies.

### Highlights

- Reuse styles, select RGB colors and restore nested ANSI styles in the native renderer. Multiline text preserves isolated Unicode surrogates.
- Enable ANSI output on modern Windows consoles without installing Colorama or wrapping Python streams.
- Try six experimental styling adapters for Colorama, termcolor, Click, yachalk, Blessed and Rich. See the [migration guide](docs/migration.md) for examples and limits.
- Get autocomplete for named colors and style chains with bundled type stubs.

### Upgrading from 4.x

- The Python-only backend is gone. Wheels target CPython 3.11–3.15 on Linux x86-64 and ARM64 (glibc 2.28+), Windows x86-64 and macOS Apple silicon. [Building from source](CONTRIBUTING.md#build-from-source) requires Rust and uses maturin.
- Builders and color values are no longer dataclasses. Use the public style methods instead of dataclass helpers. Theme extensions are read-only. Call `theme.extend(...)` and keep the returned style.
- Overload signatures live in type stubs. Runtime introspection with `typing.get_overloads()` can return fewer signatures.

[Earlier releases](https://github.com/samedit66/coloredstrings/releases)
