"""Render Spectrum charts and README tables from the same measurements."""

import argparse
import csv
import math
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
MEDIA = ROOT / "media"


def chart(
    title: str,
    case: str,
    labels: tuple[str, str, str],
    rows: dict[str, tuple[float, float]],
    digits: int,
) -> tuple[str, str]:
    height = 217 + len(rows) * 51
    step = 50 if digits == 1 else 10
    limit = math.ceil(max(max(v) for v in rows.values()) / step) * step
    svg = (
        (HERE / "chart.svg.in")
        .read_text(encoding="utf-8")
        .replace("$height", str(height))
        .replace("$title", title)
        .replace("$case", case)
    )
    for x, label in zip((41, 280, 681), labels, strict=True):
        svg += f'    <text class="unit" x="{x}" y="180">{label}</text>\n'
    table = ["| " + " | ".join(labels) + " |", "| --- | ---: | ---: |"]
    for i, (name, values) in enumerate(sorted(rows.items(), key=lambda row: row[1][0])):
        highlight = name == "coloredstrings"
        weight = ' font-weight="bold"' if highlight else ""
        ink = ' class="paper"' if highlight else ""
        track = 'class="paper" opacity=".19"' if highlight else 'class="track"'
        bar = 'class="paper"' if highlight else 'class="bar"'
        time = "time paper" if highlight else "time"
        svg += f'    <g transform="translate(0 {221 + i * 51})"{weight}>\n'
        if highlight:
            svg += '      <rect x="28" y="-25" width="1024" height="50" class="ink"/>\n'
        svg += f'      <text x="41" y="8"{ink}>{escape(name)}</text>\n'
        cells = [name]
        for x, val in zip((280, 681), values, strict=True):
            label = f"{val:,.{digits}f}"
            cells.append(label + " ns")
            svg += f'      <rect x="{x}" y="-7" width="263" height="14" {track}/>\n'
            svg += f'      <rect x="{x}" y="-7" width="{val * 263 / limit:.2f}" height="14" {bar}/>\n'
            svg += f'      <text x="{x + 358}" y="8" class="{time}">{label}</text>\n'
        svg += "    </g>\n"
        if highlight:
            cells = [f"**{cell}**" for cell in cells]
        table.append("| " + " | ".join(cells) + " |")
    return svg + "  </g>\n</svg>\n", "\n".join(table)


def read(path: Path, columns: tuple[str, str]) -> dict[str, tuple[float, float]]:
    with path.open(encoding="utf-8") as file:
        rows = csv.reader(file)
        if next(rows) != ["library", *columns]:
            raise ValueError(path)
        return {name: (float(a), float(b)) for name, a, b in rows}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    py = read(HERE / "results/python.csv", ("32", "1024"))
    rust = read(HERE / "results/rust.csv", ("owned_ns", "reused_ns"))
    python_chart, python_table = chart(
        "Python", "Bold red", ("Library", "32 characters", "1,024 characters"), py, 1
    )
    rust_chart, rust_table = chart(
        "Rust core", "Red · 32 bytes", ("Crate", "New String", "Reused buffer"), rust, 2
    )
    short, long = py["coloredstrings"]
    owned, reused = rust["coloredstrings"]
    readme = ROOT / "README.md"
    start = "<!-- benchmarks -->"
    end = "<!-- /benchmarks -->"
    head, rest = readme.read_text(encoding="utf-8").split(start)
    _, tail = rest.split(end)
    block = f"""
🔥 **{short:.0f} ns to turn 32 characters bold red.** With `error = cs.red.bold` saved, Python took **{long:.1f} ns** for 1,024 ASCII characters.

![Bold red text in Python. A saved style takes {short:.1f} ns for 32 characters and {long:.1f} ns for 1,024.](https://raw.githubusercontent.com/samedit66/coloredstrings/main/media/benchmark.svg)

<details>
<summary>Python timings</summary>

{python_table}

</details>

**Rust hits {reused:.2f} ns** with a reusable buffer. Returning a fresh `String` took **{owned:.2f} ns** for the same 32 bytes in red.

![Rust benchmark for red text. New String in {owned:.2f} ns, reused buffer in {reused:.2f} ns.](https://raw.githubusercontent.com/samedit66/coloredstrings/main/media/benchmark-rust.svg)

<details>
<summary>Rust timings</summary>

{rust_table}

</details>
"""
    for path, text in [
        (MEDIA / "benchmark.svg", python_chart),
        (MEDIA / "benchmark-rust.svg", rust_chart),
        (readme, head + start + block + end + tail),
    ]:
        if path.read_text(encoding="utf-8") != text:
            if args.check:
                raise SystemExit(
                    f"Run python benchmarks/render.py to refresh {path.name}"
                )
            path.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
