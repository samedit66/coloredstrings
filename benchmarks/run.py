"""Measure both frontends. Store local numbers separately from published results."""

import csv
import statistics
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "target/benchmarks"


def save(name: str, labels: tuple[str, str], rows: dict[str, dict[str, float]]) -> None:
    with (OUT / name).open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["library", *labels])
        for lib, values in sorted(rows.items(), key=lambda item: item[1][labels[0]]):
            writer.writerow([lib, *(values[k] for k in labels)])


def measure_python() -> None:
    subprocess.run(
        [sys.executable, str(ROOT / "benchmarks/compare.py")], cwd=OUT, check=True
    )
    data: dict[str, dict[str, float]] = defaultdict(dict)
    with (OUT / "benchmark.csv").open(encoding="utf-8") as file:
        for row in csv.DictReader(file):
            if row["case"] == "bold_red_reused":
                data[row["library"]][row["chars"]] = float(row["median_ns"])
    save("python.csv", ("32", "1024"), data)


def measure_rust() -> None:
    fields = ("owned_ns", "reused_ns")
    runs: dict[tuple[str, str, str], list[float]] = defaultdict(list)
    for i in range(3):
        path = OUT / f"rust-{i + 1}.csv"
        with path.open("w", encoding="utf-8") as file:
            subprocess.run(
                [
                    "cargo",
                    "bench",
                    "--locked",
                    "-p",
                    "coloredstrings-core",
                    "--bench",
                    "compare",
                ],
                stdout=file,
                check=True,
                cwd=ROOT,
            )
        samples: dict[tuple[str, str, str], list[float]] = defaultdict(list)
        with path.open(encoding="utf-8") as file:
            for row in csv.DictReader(file):
                for field in fields:
                    samples[row["bytes"], row["library"], field].append(
                        float(row[field])
                    )
        for key, series in samples.items():
            if len(series) != 11:
                raise ValueError(f"Incomplete run for {key}")
            runs[key].append(statistics.median(series))
    data: dict[str, dict[str, float]] = defaultdict(dict)
    for (size, lib, field), series in runs.items():
        if len(series) != 3:
            raise ValueError(f"Missing runs for {lib}")
        median = statistics.median(series)
        print(size, lib, field, median)
        if size == "32":
            data[lib.replace("anstyle-cached", "anstyle (cached)")][field] = median
    save("rust.csv", fields, data)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    measure_python()
    measure_rust()
