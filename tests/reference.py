"""Independent renderer for differential tests. Never shipped in the package."""

import coloredstrings.types as types
from coloredstrings import StyleBuilder

_ESC = "\x1b["
_RESET = _ESC + "0m"


def render(
    style: StyleBuilder,
    *args: object,
    sep: str = " ",
    mode: types.ColorMode | None = None,
) -> str:
    text = sep.join(map(str, args))
    depth = style.mode if mode is None else mode
    if depth == types.ColorMode.NO_COLOR:
        return "" if style.only_visible_if_colors_enabled else text
    return _build_codes(
        depth, style.fg, style.bg, tuple(style.attrs), style.url
    ).render(text, style.only_visible_if_colors_enabled)


def palette(r: int, g: int, b: int) -> int:
    if abs(r - g) <= 1 and abs(r - b) <= 1:
        if r < 8:
            return 16
        if r > 248:
            return 231
        return 232 + round((r - 8) * 24 / 247)
    return 16 + 36 * round(r / 51) + 6 * round(g / 51) + round(b / 51)


def ansi16(index: int) -> int:
    if index < 16:
        return 30 + index % 8 + 60 * (index >= 8)
    if index >= 232:
        return 37 if (index - 232) * 10 + 8 >= 128 else 30
    r, rest = divmod(index - 16, 36)
    g, b = divmod(rest, 6)
    return 30 + (r >= 3) + 2 * (g >= 3) + 4 * (b >= 3) + 60 * (5 in (r, g, b))


class _StyleCodes:
    __slots__ = ("prefix", "start", "end", "pairs", "reset")

    def __init__(
        self,
        prefix: str,
        start: str,
        end: str,
        pairs: tuple[types.CodePair, ...],
        reset: bool,
    ) -> None:
        self.prefix = prefix
        self.start = start
        self.end = end
        self.pairs = pairs
        self.reset = reset

    prefix: str
    start: str
    end: str
    pairs: tuple[types.CodePair, ...]
    reset: bool

    def render(self, text: str, visible: bool) -> str:
        if not text and (visible or not self.reset):
            return ""

        if "\x1b" in text:
            # Preserve the inner closing codes and restore each outer style.
            for pair in self.pairs:
                text = text.replace(pair.end, pair.end + pair.start)
            if _RESET in text:
                text = text.replace(_RESET, _RESET + self.start)

        if "\n" in text:
            import re

            text = re.sub(
                r"(\r?\n)", lambda m: self.end + m.group(1) + self.start, text
            )
        return f"{self.prefix}{text}{self.end}"


def _build_codes(
    mode: types.ColorMode,
    fg: types.Color | None,
    bg: types.Color | None,
    attrs: tuple[types.Attribute, ...],
    url: str | None = None,
) -> _StyleCodes:
    reset = types.Attribute.RESET in attrs
    pairs = []
    if fg is not None:
        pairs.append(code_pair(fg, is_bg=False, mode=mode))
    if bg is not None:
        pairs.append(code_pair(bg, is_bg=True, mode=mode))
    pairs.extend(code_pair(a, False, mode) for a in attrs if a != types.Attribute.RESET)

    if url is not None:
        pairs.append(
            types.CodePair(
                start=f"\x1b]8;;{url}\x1b\\",
                end="\x1b]8;;\x1b\\",
            )
        )

    start = "".join(p.start for p in pairs)
    end = "".join(p.end for p in reversed(pairs))
    return _StyleCodes(
        (_RESET if reset else "") + start, start, end, tuple(pairs), reset
    )


def code_pair(
    style: types.Attribute | types.Color,
    is_bg: bool = False,
    mode: types.ColorMode = types.ColorMode.EXTENDED_256,
) -> types.CodePair:
    assert mode != types.ColorMode.NO_COLOR

    if isinstance(style, types.Attribute):
        if style == types.Attribute.RESET:
            return types.CodePair(start=f"{_ESC}0m", end="")

        return types.CodePair(
            start=f"{_ESC}{style.value.start}m",
            end=f"{_ESC}{style.value.end}m",
        )

    prefix = "48" if is_bg else "38"

    if isinstance(style, types.Ansi16Color):
        code = str((style.as_bg() if is_bg else style.value).start)

    elif isinstance(style, types.Rgb) and mode == types.ColorMode.TRUE_COLOR:
        code = f"{prefix};2;{style.r};{style.g};{style.b}"
    else:
        index = (
            palette(style.r, style.g, style.b)
            if isinstance(style, types.Rgb)
            else style.index
        )
        if mode == types.ColorMode.ANSI_16:
            v = ansi16(index)
            code = str(v + 10 if is_bg else v)
        else:
            code = f"{prefix};5;{index}"

    return types.CodePair(
        start=f"{_ESC}{code}m",
        end=f"{_ESC}{'49' if is_bg else '39'}m",
    )
