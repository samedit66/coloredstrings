"""Shared SGR parameters, independent of the output stream."""

from ..types import Ansi16Color

RGB = tuple[int, int, int]
FG: dict[str, str] = {c.name.lower(): str(c.value.start) for c in Ansi16Color}
BG: dict[str, str] = {c.name.lower(): str(c.as_bg().start) for c in Ansi16Color}
RESET = "\033[0m"


def color(value: str | int | RGB, background: bool = False) -> str:
    if isinstance(value, str):
        return (BG if background else FG)[value]
    prefix = "48" if background else "38"
    if isinstance(value, int):
        if 0 <= value <= 255:
            return f"{prefix};5;{value}"
    elif len(value) == 3 and all(isinstance(v, int) and 0 <= v <= 255 for v in value):
        return f"{prefix};2;{value[0]};{value[1]};{value[2]}"
    raise ValueError(f"Unknown color {value!r}")


def sgr(code: str | int) -> str:
    return f"\033[{code}m"


def combine(text: str, codes: list[str]) -> str:
    return (sgr(";".join(codes)) if codes else "") + text + RESET
