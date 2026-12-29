# Building the native wheel

The Python and platform wheels share one distribution name, version and public API. The platform wheel includes `coloredstrings._native`. The default PEP 517 backend stays `uv_build` so installing the sdist never requires Rust. The warning from maturin about the different build backend is expected.

From the repository root with a current Rust toolchain, uv and CPython, run these commands in a POSIX shell with a fresh output directory.

```sh
uv sync --frozen --no-install-project
uv build --no-sources -o dist
uvx maturin@1.17.3 build --locked --release -i "$(uv run --no-sync python -c 'import sys; print(sys.executable)')" -o dist
uv pip install --reinstall --no-index --find-links dist coloredstrings
uv run --no-sync python -c "from coloredstrings import StyleBuilder; from coloredstrings._native import StyleBase; assert issubclass(StyleBuilder, StyleBase)"
uv run --no-sync pytest -q
COLOREDSTRINGS_PURE_PYTHON=1 uv run --no-sync pytest -q
```

Keep `--no-sync` when testing wheels so uv does not reinstall the editable Python project. Rebuild and reinstall the wheel after source changes. The first request for a style loads the builder and tries to load the extension. Set `COLOREDSTRINGS_PURE_PYTHON=1` before importing coloredstrings to force Python rendering.

Python owns the public dataclass, color detection and ANSI code generation. Rust creates the concrete CPython type with a vectorcall slot. The native builder constructs derived colors and attributes with a fresh render cache. Subclasses retain the dataclass replacement path so custom fields survive.

The native path can import the package and render a string without importing dataclasses or typing. The first request for dataclass metadata or generated methods such as repr applies the standard frozen dataclass decorator to the existing class. This shifts some startup cost to that first request.

The first lookup of `rgb` imports `typing` and registers both overloads if needed. Subsequent calls use the original method directly. Saved references support `typing.get_overloads` and `typing.clear_overloads`.

For a single string argument, Rust restores nested styles and handles LF and CRLF line breaks. It writes plain output into a single Unicode allocation. Empty input, disabled colors, string subclasses, keyword arguments and multi-argument calls use Python. The extension uses the CPython API for the interpreter it was built against. Build a separate wheel for each supported CPython version.

For Rust development, run `cargo fmt --check` and `cargo clippy --locked -- -D warnings` in this directory.

The vectorcall fast path keeps short ASCII prefixes and suffixes inline. It copies one-, two- and four-byte Unicode code units while checking for control characters in the same pass. It never caches user messages. The general renderer handles longer codes and control sequences. Long strings use aligned writes and overlapping edge blocks. For one SGR style, the ASCII renderer can record up to 16 insertion points before allocating the output. Additional insertions and multiline input use the general renderer. Hyperlinks and unpaired surrogates retain ordered replacement. Named style descriptors share the Python getter's single cached parent and child. This bounds retention even for long chains.

The default release build uses full LTO. Profile-guided optimization is optional and requires a separate training build. No generated profiles are needed to build the extension.
