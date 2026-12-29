from __future__ import annotations

from collections.abc import Mapping
from functools import cached_property
from io import TextIOBase

from . import color_support, stylize, types
from ._native import StyleBase, Transition, builder_type

RgbTuple = tuple[int, int, int]


@builder_type
class StyleBuilder(StyleBase):
    """A callable, immutable style backed by the native renderer."""

    def __init__(
        self,
        fg: types.Color | None = None,
        bg: types.Color | None = None,
        attrs: frozenset[types.Attribute] = frozenset(),
        next_color_for_bg: bool = False,
        mode: types.ColorMode | None = None,
        only_visible_if_colors_enabled: bool = False,
        extensions: dict[str, StyleExtension] | None = None,
        url: str | None = None,
    ) -> None:
        self._initialize(
            fg,
            bg,
            attrs,
            next_color_for_bg,
            color_support.detect_color_support() if mode is None else mode,
            only_visible_if_colors_enabled,
            {} if extensions is None else extensions,
            url,
        )

    @classmethod
    def for_stream(cls, stream: TextIOBase) -> StyleBuilder:
        """Create styles using the color mode detected for this output stream."""
        return cls(mode=color_support.detect_color_support(stream))

    def _render_args(
        self,
        *args: object,
        sep: str = " ",
        mode: types.ColorMode | None = None,
    ) -> str:
        """Normalize variadic calls and mode overrides before native rendering."""
        text = str(args[0]) if len(args) == 1 else sep.join(map(str, args))
        result = self._render_text(text, mode)
        if result is None:
            # Python handles multiline strings with isolated surrogates.
            return self._call_python(text, mode=mode)
        return result

    def _call_python(
        self,
        *args: object,
        sep: str = " ",
        mode: types.ColorMode | None = None,
    ) -> str:
        text = str(args[0]) if len(args) == 1 else sep.join(map(str, args))
        if mode is None or mode == self.mode:
            codes = self._codes
        elif mode == types.ColorMode.NO_COLOR:
            codes = None
        else:
            codes = stylize._compile(mode, self.fg, self.bg, self.attrs, self.url)

        if codes is None:
            return "" if self.only_visible_if_colors_enabled else text
        if text and "\x1b" not in text and "\n" not in text:
            return f"{codes.prefix}{text}{codes.end}"
        return codes.render(text, self.only_visible_if_colors_enabled)

    @cached_property
    def _codes(self) -> stylize._StyleCodes | None:
        if self.mode == types.ColorMode.NO_COLOR:
            return None
        return stylize._compile(self.mode, self.fg, self.bg, self.attrs, self.url)

    def color_mode(self, mode: types.ColorMode) -> StyleBuilder:
        return self._replace(mode=mode)

    on = Transition.background()

    black = Transition.color(types.Ansi16Color.BLACK)
    red = Transition.color(types.Ansi16Color.RED)
    green = Transition.color(types.Ansi16Color.GREEN)
    yellow = Transition.color(types.Ansi16Color.YELLOW)
    blue = Transition.color(types.Ansi16Color.BLUE)
    magenta = Transition.color(types.Ansi16Color.MAGENTA)
    cyan = Transition.color(types.Ansi16Color.CYAN)
    white = Transition.color(types.Ansi16Color.WHITE)
    bright_black = Transition.color(types.Ansi16Color.BRIGHT_BLACK)

    @property
    def gray(self) -> StyleBuilder:
        return self.bright_black

    @property
    def grey(self) -> StyleBuilder:
        return self.bright_black

    bright_red = Transition.color(types.Ansi16Color.BRIGHT_RED)
    bright_green = Transition.color(types.Ansi16Color.BRIGHT_GREEN)
    bright_yellow = Transition.color(types.Ansi16Color.BRIGHT_YELLOW)
    bright_blue = Transition.color(types.Ansi16Color.BRIGHT_BLUE)
    bright_magenta = Transition.color(types.Ansi16Color.BRIGHT_MAGENTA)
    bright_cyan = Transition.color(types.Ansi16Color.BRIGHT_CYAN)
    bright_white = Transition.color(types.Ansi16Color.BRIGHT_WHITE)

    def __getattr__(self, color: str) -> StyleBuilder:
        """Resolve a theme extension or a named color in the current chain."""
        extensions: dict[str, StyleExtension] = object.__getattribute__(
            self, "extensions"
        )
        extension = extensions.get(color)
        if isinstance(extension, StyleBuilder):
            return self._with_extension(extension)
        if isinstance(extension, (str, tuple)):
            return self.rgb(extension)
        if extension is not None:
            return extension
        try:
            return self.rgb(color)
        except ValueError:
            raise AttributeError(color) from None

    def _with_extension(self, extension: StyleBuilder) -> StyleBuilder:
        style = self
        if extension.fg is not None:
            style = style._with_color(extension.fg)
        return style._replace(
            bg=extension.bg if extension.bg is not None else style.bg,
            attrs=style.attrs | extension.attrs,
            next_color_for_bg=extension.next_color_for_bg or style.next_color_for_bg,
            only_visible_if_colors_enabled=(
                style.only_visible_if_colors_enabled
                or extension.only_visible_if_colors_enabled
            ),
            url=extension.url if extension.url is not None else style.url,
            extensions={**extension.extensions, **self.extensions},
        )

    def hex(self, color_code: str) -> StyleBuilder:
        import warnings

        warnings.warn(
            "`hex` is deprecated. Use `rgb` instead.", DeprecationWarning, stacklevel=2
        )
        return self.rgb(color_code)

    reset = Transition.attribute(types.Attribute.RESET)
    bold = Transition.attribute(types.Attribute.BOLD)
    dim = Transition.attribute(types.Attribute.DIM)

    @property
    def faint(self) -> StyleBuilder:
        return self.dim

    @property
    def dark(self) -> StyleBuilder:
        return self.dim

    italic = Transition.attribute(types.Attribute.ITALIC)
    underline = Transition.attribute(types.Attribute.UNDERLINE)
    blink = Transition.attribute(types.Attribute.SLOW_BLINK)

    @property
    def slow_blink(self) -> StyleBuilder:
        return self.blink

    rapid_blink = Transition.attribute(types.Attribute.RAPID_BLINK)
    inverse = Transition.attribute(types.Attribute.INVERSE)

    @property
    def reverse(self) -> StyleBuilder:
        return self.inverse

    hidden = Transition.attribute(types.Attribute.HIDDEN)

    @property
    def concealed(self) -> StyleBuilder:
        return self.hidden

    strike = Transition.attribute(types.Attribute.STRIKE)

    @property
    def strikethrough(self) -> StyleBuilder:
        return self.strike

    framed = Transition.attribute(types.Attribute.FRAMED)
    encircle = Transition.attribute(types.Attribute.ENCIRCLE)

    @property
    def circle(self) -> StyleBuilder:
        return self.encircle

    overline = Transition.attribute(types.Attribute.OVERLINE)
    double_underline = Transition.attribute(types.Attribute.DOUBLE_UNDERLINE)

    visible = Transition.visible()

    def link(self, url: str) -> StyleBuilder:
        return self._replace(url=url)

    def extend(
        self,
        style_dict: Mapping[str, StyleExtension] | None = None,
        **styles: StyleExtension,
    ) -> StyleBuilder:
        """Merge a named theme. Keyword entries override the mapping."""
        return self._replace(
            extensions={
                **self.extensions,
                **(style_dict or {}),
                **styles,
            },
        )


StyleExtension = str | RgbTuple | StyleBuilder
