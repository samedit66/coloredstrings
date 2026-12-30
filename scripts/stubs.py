"""Synchronize static completions with the runtime palette without importing it at startup."""

import argparse
import csv
import inspect
import subprocess
from pathlib import Path
from textwrap import indent

from coloredstrings._native import Transition
from coloredstrings.style_builder import StyleBuilder
from coloredstrings.types import Ansi16Color, Attribute, ColorMode

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "src/coloredstrings"
STYLE_NAMES = {
    name
    for name, descriptor in inspect.getmembers_static(StyleBuilder)
    if not name.startswith("_") and isinstance(descriptor, (Transition, property))
}
PACKAGE_EXPORTS = {
    "ColorMode",
    "StyleBuilder",
    "style",
    "strip_ansi",
    "color256",
    "color_mode",
    "extend",
    "link",
    "rgb",
}
with (ROOT / "crates/core/colors.csv").open(encoding="ascii") as palette:
    _NAMED_COLORS: dict[str, tuple[int, int, int]] = {
        row["name"]: (int(row["r"]), int(row["g"]), int(row["b"]))
        for row in csv.DictReader(palette)
    }


def style_description(name: str, style: object) -> str:
    if not isinstance(style, StyleBuilder):
        raise ValueError(
            f"StyleBuilder.{name} returned {type(style).__name__}, expected a style"
        )
    color = style.fg
    if (
        style.bg is None
        and not style.next_color_for_bg
        and not style.only_visible_if_colors_enabled
        and style.url is None
        and not style.extensions
    ):
        if isinstance(color, Ansi16Color) and not style.attrs:
            label = color.name.lower().replace("_", " ")
            return f"Terminal {label}. ANSI {color.value.start} foreground, {color.as_bg().start} background."
        if color is None and len(style.attrs) == 1:
            (attr,) = style.attrs
            label = attr.name.lower().replace("_", " ").capitalize()
            return f"{label} (ANSI {attr.value.start})."
    raise ValueError(
        f"Unsupported StyleBuilder.{name} transition. Expected one ANSI foreground "
        "or one text attribute. Add an explicit description for this style."
    )


def descriptions() -> dict[str, str]:
    docs = {
        name: f"#{r:02X}{g:02X}{b:02X} · RGB({r}, {g}, {b}). Use .on.{name} for background."
        for name, (r, g, b) in _NAMED_COLORS.items()
    }
    # Standard terminal colors take precedence over CSS names, e.g. green.
    base = StyleBuilder(mode=ColorMode.NO_COLOR)
    for name in STYLE_NAMES - {"on", "visible"}:
        # Resolve aliases through the same descriptors as the public API.
        docs[name] = style_description(name, getattr(base, name))
    docs["on"] = "Apply the next color to the background."
    docs["visible"] = "Hide the entire string when colors are disabled."
    expected = {item.name.lower() for item in (*Ansi16Color, *Attribute)}
    if missing := expected - STYLE_NAMES:
        raise ValueError(f"Missing terminal styles: {sorted(missing)}")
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


def update(path: Path, new: str, check: bool) -> None:
    formatted = subprocess.run(
        ["ruff", "format", "--stdin-filename", str(path), "-"],
        input=new,
        text=True,
        capture_output=True,
        check=True,
    ).stdout
    if formatted != path.read_text(encoding="utf-8"):
        if check:
            raise SystemExit(f"{path.name} is stale. Run just format.")
        path.write_text(formatted, encoding="utf-8")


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
        update(path, new, args.check)

    path = PACKAGE / "__init__.py"
    exports = sorted(PACKAGE_EXPORTS | STYLE_NAMES)
    new = replace_block(
        path.read_text(encoding="utf-8"), "exports", f"__all__ = {exports!r}"
    )
    update(path, new, args.check)


if __name__ == "__main__":
    main()
