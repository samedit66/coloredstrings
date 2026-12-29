"""Synchronize static completions with the runtime palette without importing it at startup."""

import argparse
import csv
import subprocess
from pathlib import Path
from textwrap import indent

import coloredstrings as cs
from coloredstrings.types import Ansi16Color, Attribute

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "src/coloredstrings"
with (ROOT / "crates/core/colors.csv").open(encoding="ascii") as palette:
    _NAMED_COLORS: dict[str, tuple[int, int, int]] = {
        row["name"]: (int(row["r"]), int(row["g"]), int(row["b"]))
        for row in csv.DictReader(palette)
    }


def descriptions() -> dict[str, str]:
    docs = {
        name: f"#{r:02X}{g:02X}{b:02X} · RGB({r}, {g}, {b}). Use .on.{name} for background."
        for name, (r, g, b) in _NAMED_COLORS.items()
    }
    # Standard terminal colors take precedence over CSS names, e.g. green.
    for color in Ansi16Color:
        name = color.name.lower()
        docs[name] = (
            f"Terminal {name.replace('_', ' ')}. ANSI {color.value.start} foreground, {color.as_bg().start} background."
        )
    for attr in Attribute:
        name = attr.name.lower()
        docs[name] = f"{name.replace('_', ' ').capitalize()} (ANSI {attr.value.start})."
    for alias, original in {
        "gray": "bright_black",
        "grey": "bright_black",
        "dark": "dim",
        "faint": "dim",
        "blink": "slow_blink",
        "reverse": "inverse",
        "concealed": "hidden",
        "strikethrough": "strike",
        "circle": "encircle",
    }.items():
        docs[alias] = docs[original]
    docs["on"] = "Apply the next color to the background."
    docs["visible"] = "Hide the entire string when colors are disabled."
    exports = {
        k
        for k in cs.__all__
        if k != "style" and isinstance(getattr(cs, k), cs.StyleBuilder)
    }
    if docs.keys() != exports | _NAMED_COLORS.keys():
        raise ValueError(
            f"Unmatched styles: {docs.keys() ^ (exports | _NAMED_COLORS.keys())}"
        )
    return docs


def styles(method: bool) -> str:
    receiver = "self, " if method else ""
    result = "Self" if method else "StyleBuilder"
    lines = []
    for args in (
        "color: int, g: int, b: int",
        "color: _NamedColor",
        "color: str | RgbTuple, g: int | None = None, b: int | None = None",
    ):
        lines.append(
            f'@overload\ndef rgb({receiver}{args}) -> {result}:\n    """Select a CSS color, hex string, tuple or three RGB channels."""'
        )
    for name, doc in sorted(descriptions().items()):
        if method:
            lines.append(f'@property\ndef {name}(self) -> Self:\n    """{doc}"""')
        else:
            lines.append(f'{name}: StyleBuilder\n"""{doc}"""')
    return indent("\n".join(lines), "    " if method else "")


def replace_block(text: str, name: str, block: str) -> str:
    begin = f"# BEGIN generated {name}\n"
    end = f"# END generated {name}"
    prefix, rest = text.split(begin)
    _, suffix = rest.split(end)
    return (
        prefix
        + begin
        + block
        + "\n"
        + ("    " if block.startswith("    ") else "")
        + end
        + suffix
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for module in ("style_builder", "__init__"):
        path = PACKAGE / f"{module}.pyi"
        old = path.read_text(encoding="utf-8")
        new = replace_block(old, "styles", styles(module == "style_builder"))
        if module == "style_builder":
            names = ", ".join(map(repr, sorted(_NAMED_COLORS)))
            new = replace_block(
                new, "colors", f"_NamedColor: TypeAlias = Literal[{names}]"
            )
        new = subprocess.run(
            ["ruff", "format", "--stdin-filename", str(path), "-"],
            input=new,
            text=True,
            capture_output=True,
            check=True,
        ).stdout
        if new != old:
            if args.check:
                raise SystemExit(f"{path.name} is stale. Run just format.")
            path.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    main()
