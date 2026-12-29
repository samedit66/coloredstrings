# Build the Rust renderer

Use CPython 3.11–3.15, uv and a Rust toolchain. Run from the repository root in a POSIX shell with an empty `dist/`.

```sh
uv sync --frozen --no-install-project
uvx maturin@1.17.3 build --locked --release -i "$(uv run --no-sync python -c 'import sys; print(sys.executable)')" -o dist
uv pip install --reinstall --no-index --find-links dist coloredstrings
uv run --no-sync python -c "from coloredstrings import StyleBuilder; from coloredstrings._native import StyleBase; assert issubclass(StyleBuilder, StyleBase)"
uv run --no-sync pytest -q
COLOREDSTRINGS_PURE_PYTHON=1 uv run --no-sync pytest -q
```

Keep `--no-sync` to test the installed wheel. The default `uv build` backend builds the portable Python package, so maturin’s backend warning is expected.

Set `COLOREDSTRINGS_PURE_PYTHON=1` before import to force Python rendering.
