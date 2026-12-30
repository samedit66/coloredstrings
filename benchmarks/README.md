# Run the benchmarks

Run from the repository root. Both charts use release builds on Apple M4, macOS arm64. They measure different styles and output types, so compare libraries within each chart.

Run `just bench` with [the development tools](../CONTRIBUTING.md#build-from-source). It rebuilds the extension, runs the Python comparison with isolated benchmark dependencies and runs the Rust benchmark three times. The measurements and chart inputs go into `target/benchmarks/`. This leaves the README unchanged.

## Python

[compare.py](compare.py) verifies the output, warms up each case and measures 11 rounds in randomized order. It writes the samples and median nanoseconds per call to `benchmark.csv`. Import time and terminal I/O are excluded.

The Python chart uses `bold_red_reused` on CPython 3.11.15 with 32 and 1,024 ASCII characters. It reuses styles where supported. Colorama concatenates precomputed strings. Click and termcolor take options on each call.

The script also tests plain red, inline styles and nested resets. In the reset case only coloredstrings restored the outer style. Inspect the printed escape sequences to see the difference.

### Python wrapper

[wrapper.py](wrapper.py) measures import, first use, aliases, subclass overrides, prepared styles and terminal detection. It runs with `FORCE_COLOR=1` until the terminal tests. Each run starts a fresh interpreter with `-S` and collects garbage before timing the import. The CSV records 60 cold samples and 15 warmed rounds per case in nanoseconds. The first `strip_ansi` measurement follows styling. Garbage collection can shift costs between stages, so compare their combined time in `import_style_strip` too.

Run `just bench` for the current checkout. To compare two checkouts, build each with the same CPython version and `uv sync --frozen --reinstall-package coloredstrings`. Then run the following command from the current checkout.

```sh
uv run --no-sync python benchmarks/wrapper.py --baseline ../coloredstrings-main/src
```

The script alternates checkout order and pairs hash seeds. Both versions appear in `target/benchmarks/wrapper.csv`. The published charts use separate measurements.

## Rust

```sh
cargo bench --locked -p coloredstrings-core --bench compare
```

The Rust chart uses 32 ASCII bytes and a fixed red style. Each crate returns a new `String` or writes into a cleared, preallocated buffer. Cached anstyle uses a precomputed prefix and reset. The other anstyle row formats both codes on each call.

Run three times and take the median of the three run medians for each case. Each run rotates the library order over 11 measured rounds after warmup. The benchmark also covers 1,024 and 4,096 bytes.

## Refresh the charts

The published CSVs record the Apple M4 run with CPython 3.11.15 and rustc 1.97.1. To reproduce both SVGs and the README tables, run `python benchmarks/render.py`. Use `--check` to detect stale output.

To publish a new baseline, review the raw rounds from `just bench`, copy `python.csv` and `rust.csv` from `target/benchmarks/` into `benchmarks/results/`, then run the renderer. Update the machine and toolchain details if they changed. If the rounded headline changes, update the two header SVGs and export the PNGs at twice their original width.
