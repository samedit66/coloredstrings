from collections.abc import Iterable
from functools import lru_cache

import coloredstrings.types as types

_ESC = "\x1b["
_RESET = _ESC + "0m"


def stylize(
    text: str,
    mode: types.ColorMode = types.ColorMode.EXTENDED_256,
    fg: types.Color | None = None,
    bg: types.Color | None = None,
    attrs: Iterable[types.Attribute] = (),
    only_visible_if_colors_enabled: bool = False,
    url: str | None = None,
) -> str:
    if mode == types.ColorMode.NO_COLOR:
        return "" if only_visible_if_colors_enabled else text

    return _compile(mode, fg, bg, attrs, url).render(
        text, only_visible_if_colors_enabled
    )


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


def _compile(
    mode: types.ColorMode,
    fg: types.Color | None,
    bg: types.Color | None,
    attrs: Iterable[types.Attribute],
    url: str | None,
) -> _StyleCodes:
    if url is None:
        return _cached_codes(mode, fg, bg, tuple(attrs))
    return _build_codes(mode, fg, bg, tuple(attrs), url)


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


# Keep arbitrary link destinations out of the shared cache.
_cached_codes = lru_cache(maxsize=256)(_build_codes)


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
        from . import ansi_conversions

        index = (
            ansi_conversions.rgb_to_ansi_256(style.r, style.g, style.b)
            if isinstance(style, types.Rgb)
            else style.index
        )
        if mode == types.ColorMode.ANSI_16:
            v = ansi_conversions.ansi_256_to_ansi_16(index)
            code = str(v + 10 if is_bg else v)
        else:
            code = f"{prefix};5;{index}"

    return types.CodePair(
        start=f"{_ESC}{code}m",
        end=f"{_ESC}{'49' if is_bg else '39'}m",
    )
