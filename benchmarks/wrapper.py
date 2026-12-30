"""Measure the Python wrapper in fresh interpreters with a fixed color mode."""

import sys
from time import perf_counter_ns


def sample(warm: bool) -> None:
    import gc

    # Clear objects left by compiling the benchmark before timing imports.
    gc.collect()
    start = perf_counter_ns()
    import coloredstrings as cs

    imported = perf_counter_ns()
    text = cs.red.bold("ok")
    rendered = perf_counter_ns()
    plain = cs.strip_ansi(text)
    stripped = perf_counter_ns()
    assert plain == "ok" and text != plain
    print("import", imported - start)
    print("first_style", rendered - imported)
    print("first_strip_after_style", stripped - rendered)
    print("import_style_strip", stripped - start)
    if not warm:
        return

    import os
    import timeit

    from coloredstrings.color_support import detect_color_support

    class Custom(cs.StyleBuilder):
        @property
        def dim(self) -> "Custom":
            return self.bold

    class Terminal:
        def isatty(self) -> bool:
            return True

    def measure(expr: str, count: int = 100_000, **bindings: object) -> None:
        timer = timeit.Timer(expr, globals=bindings)
        timer.timeit(500)
        print(expr, timer.timeit(count) * 1e9 / count)

    style = cs.red
    custom = Custom().red
    assert custom.faint is custom.bold
    for alias in (
        "gray",
        "grey",
        "faint",
        "dark",
        "slow_blink",
        "reverse",
        "concealed",
        "strikethrough",
        "circle",
    ):
        measure(f"style.{alias}", style=style)
    measure("custom.faint", custom=custom)
    measure('cs.red.faint("ok")', cs=cs)
    measure("cs.StyleBuilder()", cs=cs)
    measure("cs.red.bold", cs=cs)
    measure("prepared(short)", prepared=style.bold, short="x" * 32)
    measure("prepared(long)", prepared=style.bold, long="x" * 1024)
    measure("cs.strip_ansi(text)", cs=cs, text=text)

    tty = Terminal()
    measure("detect(forced)", 5_000, detect=detect_color_support, forced=tty)
    del os.environ["FORCE_COLOR"]
    os.environ["TERM"] = "xterm-256color"
    if sys.platform != "win32":
        assert detect_color_support(tty) == cs.ColorMode.EXTENDED_256
    assert detect_color_support(sys.stdout) == cs.ColorMode.NO_COLOR
    measure("detect(tty)", 5_000, detect=detect_color_support, tty=tty)
    measure("detect(pipe)", 5_000, detect=detect_color_support, pipe=sys.stdout)
    measure("cs.StyleBuilder.for_stream(tty)", 5_000, cs=cs, tty=tty)


def main() -> None:
    import argparse
    import csv
    import os
    import statistics
    import subprocess
    from collections import defaultdict
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--baseline",
        type=Path,
        help="Directory containing a second built coloredstrings package",
    )
    args = parser.parse_args()
    packages = {"current": root / "src"}
    if args.baseline:
        packages["baseline"] = args.baseline.resolve()
    rows: dict[tuple[str, str], list[float]] = defaultdict(list)
    # Retain system paths on Windows without inheriting terminal or CI overrides.
    env = {
        k: os.environ[k] for k in ("PATH", "SYSTEMROOT", "WINDIR") if k in os.environ
    }
    for i in range(-1, 60):
        for label in packages if i % 2 else reversed(packages):
            output = subprocess.check_output(
                [sys.executable, "-S", __file__, "--warm" if i < 15 else "--cold"],
                env=dict(
                    env,
                    PYTHONPATH=str(packages[label]),
                    FORCE_COLOR="1",
                    PYTHONHASHSEED=str(i + 1),
                ),
                text=True,
            )
            if i >= 0:
                for line in output.splitlines():
                    case, value = line.rsplit(" ", 1)
                    rows[case, label].append(float(value))

    path = root / "target/benchmarks/wrapper.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["case", "package", "median_ns", "samples_ns"])
        for (case, label), values in rows.items():
            median = statistics.median(values)
            writer.writerow([case, label, median, " ".join(map(str, values))])
            print(f"{case:32} {label:10} {median:12.2f} ns")


if __name__ == "__main__":
    if sys.argv[1:] in (["--warm"], ["--cold"]):
        sample(sys.argv[1] == "--warm")
    else:
        main()
