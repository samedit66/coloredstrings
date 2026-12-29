# Run the benchmarks

Run from the repository root. Both charts use release builds on Apple M4, macOS arm64. They measure different styles and output types, so compare libraries within each chart.

## Python

Use uv, CPython 3.11–3.15 and Rust to [build and install the native wheel](../native/README.md).

```sh
uv run --no-sync --with colorama==0.4.6 --with click==8.5.1 --with rich==15.0.0 --with termcolor==3.4.0 --with blessed==1.53.0 --with colored==2.3.2 python benchmarks/compare.py
```

The script verifies the output, warms up each case and measures 11 rounds in randomized order. It writes the samples and median nanoseconds per call to `benchmark.csv`. Import time and terminal I/O are excluded.

The Python chart uses `bold_red_reused` on CPython 3.11.15 with 32 and 1,024 ASCII characters. It reuses styles where supported. Colorama concatenates precomputed strings. Click and termcolor take options on each call.

The script also tests plain red, inline styles and nested resets. In the reset case, Colorama took 26 ns and coloredstrings took 68 ns. Only coloredstrings restored the outer style. Inspect the printed escape sequences to see the difference.

## Rust

```sh
cargo bench --locked --manifest-path native/core/Cargo.toml --bench compare
```

The Rust chart uses 32 ASCII bytes and a fixed red style. Each crate returns a new `String` or writes into a cleared, preallocated buffer. Cached anstyle uses a precomputed prefix and reset. The other anstyle row formats both codes on each call.

Run three times and take the median of the three run medians for each case. Each run rotates the library order over 11 measured rounds after warmup. The benchmark also covers 1,024 and 4,096 bytes.
