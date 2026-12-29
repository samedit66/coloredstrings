# Styling benchmarks

Build and install the [native wheel](../native/README.md) first. From the repository root, run

```sh
uv run --no-sync --with colorama==0.4.6 --with click==8.5.1 --with rich==15.0.0 --with termcolor==3.4.0 --with blessed==1.53.0 --with colored==2.3.2 python benchmarks/compare.py
```

The script verifies styled output, warms up each expression and shuffles the cases across 11 rounds. It prints median nanoseconds and relative interquartile ranges, then writes the samples to `benchmark.csv` in the current directory. The README uses the `red` rows. The other cases measure reuse, inline style construction and nested resets. Check the printed escape sequences before comparing nested output because libraries differ in how they handle resets.
