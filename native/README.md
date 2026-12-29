# Rust core

Use CPython 3.11–3.15, uv and Rust. Run from the repository root.

```sh
uv build --no-sources
bash scripts/test-wheels.sh --prebuilt
```

The wheel includes the native extension. Run `uv sync --reinstall-package coloredstrings` after changing Rust code to refresh an editable installation.

## Rust benchmark

```sh
cargo bench --locked --manifest-path native/core/Cargo.toml --bench compare
```

The benchmark measures a plain red UTF-8 line in an owned String and in a reusable buffer. It checks for color and a closing escape. Libraries use different reset sequences. Competitors are dev dependencies of the Rust benchmark only.
