# Run the benchmarks

You need CPython 3.11–3.15 and uv. [Build and install the native wheel](../native/README.md) with Rust first. Then run this from the repository root.

```sh
uv run --no-sync --with colorama==0.4.6 --with click==8.5.1 --with rich==15.0.0 --with termcolor==3.4.0 --with blessed==1.53.0 --with colored==2.3.2 python benchmarks/compare.py
```

The script verifies the output, warms up each case and measures 11 rounds in randomized order. It writes the samples and median nanoseconds per call to `benchmark.csv`. Import time and terminal I/O are excluded.

| README result | Case | Expression |
| --- | --- | --- |
| 21 ns | `bold_red_reused` | `error(text)` after `error = cs.red.bold` |
| 31 ns | `red` | `cs.red(text)` |

Both numbers use 32 ASCII characters on Apple M4, macOS arm64, CPython 3.11.15 and a Rust release build. Both charts use the `red` case, with 32 and 1,024 characters on the same linear scale. Colorama uses concatenation with precomputed ANSI constants.

Results depend on the workload. In the nested reset case, Colorama took 25 ns and coloredstrings took 93 ns. Only coloredstrings restored the outer color and bold style after the reset. Compare the printed escape sequences before interpreting that case.
