from __future__ import annotations

import dataclasses
import warnings
from collections.abc import Callable, Mapping
from functools import cached_property, wraps
from typing import TextIO, TypeAlias, overload

from coloredstrings import color_support, stylize, types, utils

RgbTuple: TypeAlias = tuple[int, int, int]


def _reuse_style(
    build: Callable[[StyleBuilder], StyleBuilder],
) -> Callable[[StyleBuilder], StyleBuilder]:
    # Keep one transition per property. Caching children on their parents
    # would retain arbitrarily long chains rooted at a module-level style.
    last: tuple[StyleBuilder, StyleBuilder] | None = None

    @wraps(build)
    def get(parent: StyleBuilder) -> StyleBuilder:
        nonlocal last
        cached = last
        if cached is not None and cached[0] is parent:
            return cached[1]
        child = build(parent)
        if parent.url is None and not parent.extensions:
            last = parent, child
        return child

    return get


@dataclasses.dataclass(frozen=True)
class StyleBuilder:
    fg: types.Color | None = None
    """Foreground color."""

    bg: types.Color | None = None
    """Background color."""

    attrs: frozenset[types.Attribute] = dataclasses.field(default_factory=frozenset)
    """Styling attributes (bold, italic, etc.)."""

    next_color_for_bg: bool = False
    """Whether the next `color` method should be treated as setting the background color."""

    mode: types.ColorMode = dataclasses.field(
        default_factory=color_support.detect_color_support
    )
    """Color mode."""

    only_visible_if_colors_enabled: bool = False
    """Used for `visible` style: whether the text should be replaced with an empty string when colors are not available."""

    extensions: dict[str, StyleExtension] = dataclasses.field(default_factory=dict)
    """User-defined extension styles."""

    url: str | None = None
    """URL address for `link` style."""

    @classmethod
    def for_stream(cls, stream: TextIO) -> StyleBuilder:
        """Create styles using the color mode detected for this output stream."""
        return cls(mode=color_support.detect_color_support(stream))

    def __call__(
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
        return dataclasses.replace(self, mode=mode)

    @property
    @_reuse_style
    def on(self) -> StyleBuilder:
        return dataclasses.replace(self, next_color_for_bg=True)

    @property
    @_reuse_style
    def black(self) -> StyleBuilder:
        return self._with_color(types.Ansi16Color.BLACK)

    @property
    @_reuse_style
    def red(self) -> StyleBuilder:
        return self._with_color(types.Ansi16Color.RED)

    @property
    @_reuse_style
    def green(self) -> StyleBuilder:
        return self._with_color(types.Ansi16Color.GREEN)

    @property
    @_reuse_style
    def yellow(self) -> StyleBuilder:
        return self._with_color(types.Ansi16Color.YELLOW)

    @property
    @_reuse_style
    def blue(self) -> StyleBuilder:
        return self._with_color(types.Ansi16Color.BLUE)

    @property
    @_reuse_style
    def magenta(self) -> StyleBuilder:
        return self._with_color(types.Ansi16Color.MAGENTA)

    @property
    @_reuse_style
    def cyan(self) -> StyleBuilder:
        return self._with_color(types.Ansi16Color.CYAN)

    @property
    @_reuse_style
    def white(self) -> StyleBuilder:
        return self._with_color(types.Ansi16Color.WHITE)

    @property
    @_reuse_style
    def bright_black(self) -> StyleBuilder:
        return self._with_color(types.Ansi16Color.BRIGHT_BLACK)

    @property
    def gray(self) -> StyleBuilder:
        return self.bright_black

    @property
    def grey(self) -> StyleBuilder:
        return self.bright_black

    @property
    @_reuse_style
    def bright_red(self) -> StyleBuilder:
        return self._with_color(types.Ansi16Color.BRIGHT_RED)

    @property
    @_reuse_style
    def bright_green(self) -> StyleBuilder:
        return self._with_color(types.Ansi16Color.BRIGHT_GREEN)

    @property
    @_reuse_style
    def bright_yellow(self) -> StyleBuilder:
        return self._with_color(types.Ansi16Color.BRIGHT_YELLOW)

    @property
    @_reuse_style
    def bright_blue(self) -> StyleBuilder:
        return self._with_color(types.Ansi16Color.BRIGHT_BLUE)

    @property
    @_reuse_style
    def bright_magenta(self) -> StyleBuilder:
        return self._with_color(types.Ansi16Color.BRIGHT_MAGENTA)

    @property
    @_reuse_style
    def bright_cyan(self) -> StyleBuilder:
        return self._with_color(types.Ansi16Color.BRIGHT_CYAN)

    @property
    @_reuse_style
    def bright_white(self) -> StyleBuilder:
        return self._with_color(types.Ansi16Color.BRIGHT_WHITE)

    def color256(self, index: int) -> StyleBuilder:
        return self._with_color(types.Extended256(index=index))

    @overload
    def rgb(self, color: int, g: int, b: int) -> StyleBuilder: ...

    @overload
    def rgb(
        self,
        color: str | RgbTuple,
        g: int | None = None,
        b: int | None = None,
    ) -> StyleBuilder: ...

    def rgb(
        self,
        color: int | str | RgbTuple,
        g: int | None = None,
        b: int | None = None,
    ) -> StyleBuilder:
        """Select an RGB color by name, hex string, tuple, or three integers.

        Components must be integers from 0 through 255. The optional green
        and blue arguments are used only with an integer first argument.
        """
        if isinstance(color, int):
            if g is None or b is None:
                raise ValueError("You must specify 'green' and 'blue' components also")

            rgb = types.Rgb(r=color, g=g, b=b)
        elif isinstance(color, tuple):
            if len(color) != 3:
                raise ValueError("An RGB tuple must contain exactly three components")
            rgb = types.Rgb(*color)
        elif isinstance(color, str):
            rgb = utils.rgb_from_hex_or_named_color(color)
        else:
            raise TypeError("Expected an RGB tuple, a color string, or three integers")
        return self._with_color(rgb)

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
        return dataclasses.replace(
            style,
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
        warnings.warn(
            "`hex` is deprecated. Use `rgb` instead.", DeprecationWarning, stacklevel=2
        )
        return self.rgb(color_code)

    @property
    @_reuse_style
    def reset(self) -> StyleBuilder:
        return self._with_attrs(types.Attribute.RESET)

    @property
    @_reuse_style
    def bold(self) -> StyleBuilder:
        return self._with_attrs(types.Attribute.BOLD)

    @property
    @_reuse_style
    def dim(self) -> StyleBuilder:
        return self._with_attrs(types.Attribute.DIM)

    @property
    def faint(self) -> StyleBuilder:
        return self.dim

    @property
    def dark(self) -> StyleBuilder:
        return self.dim

    @property
    @_reuse_style
    def italic(self) -> StyleBuilder:
        return self._with_attrs(types.Attribute.ITALIC)

    @property
    @_reuse_style
    def underline(self) -> StyleBuilder:
        return self._with_attrs(types.Attribute.UNDERLINE)

    @property
    @_reuse_style
    def blink(self) -> StyleBuilder:
        return self._with_attrs(types.Attribute.SLOW_BLINK)

    @property
    def slow_blink(self) -> StyleBuilder:
        return self.blink

    @property
    @_reuse_style
    def rapid_blink(self) -> StyleBuilder:
        return self._with_attrs(types.Attribute.RAPID_BLINK)

    @property
    @_reuse_style
    def inverse(self) -> StyleBuilder:
        return self._with_attrs(types.Attribute.INVERSE)

    @property
    def reverse(self) -> StyleBuilder:
        return self.inverse

    @property
    @_reuse_style
    def hidden(self) -> StyleBuilder:
        return self._with_attrs(types.Attribute.HIDDEN)

    @property
    def concealed(self) -> StyleBuilder:
        return self.hidden

    @property
    @_reuse_style
    def strike(self) -> StyleBuilder:
        return self._with_attrs(types.Attribute.STRIKE)

    @property
    def strikethrough(self) -> StyleBuilder:
        return self.strike

    @property
    @_reuse_style
    def framed(self) -> StyleBuilder:
        return self._with_attrs(types.Attribute.FRAMED)

    @property
    @_reuse_style
    def encircle(self) -> StyleBuilder:
        return self._with_attrs(types.Attribute.ENCIRCLE)

    @property
    def circle(self) -> StyleBuilder:
        return self.encircle

    @property
    @_reuse_style
    def overline(self) -> StyleBuilder:
        return self._with_attrs(types.Attribute.OVERLINE)

    @property
    @_reuse_style
    def double_underline(self) -> StyleBuilder:
        return self._with_attrs(types.Attribute.DOUBLE_UNDERLINE)

    @property
    @_reuse_style
    def visible(self) -> StyleBuilder:
        return dataclasses.replace(self, only_visible_if_colors_enabled=True)

    def link(self, url: str) -> StyleBuilder:
        return dataclasses.replace(self, url=url)

    def extend(
        self,
        style_dict: Mapping[str, StyleExtension] | None = None,
        **styles: StyleExtension,
    ) -> StyleBuilder:
        """
        Extends `StyleBuilder` with new styles.

        Example:

        ```python
        from coloredstrings import StyleBuilder

        # Let's make a Bootstrap-like colored scheme
        style = StyleBuilder()
        style = style.extend(
            primary="blue",
            secondary=(169, 169, 169),
            success=style.green,
        )

        print(style.success("Complete!"))
        ```

        Parameters
        ----------
        style_dict :
            Optional mapping of style-name -> color. Colors can be CSS/named
            strings (e.g. `'fuchsia'` or `'#ff00aa'`), RGB tuples like (r, g, b)
            or `StyleBuilder` instances.
        **styles :
            Additional styles provided as keyword arguments (same value types
            as ``style_dict``).

        Returns
        -------
        StyleBuilder
            A new `StyleBuilder` instance with the merged extensions.
        """
        return dataclasses.replace(
            self,
            extensions={
                **self.extensions,
                **(style_dict or {}),
                **styles,
            },
        )

    def _with_attrs(self, *attrs: types.Attribute) -> StyleBuilder:
        return dataclasses.replace(self, attrs=self.attrs.union(attrs))

    def _with_color(self, color: types.Color) -> StyleBuilder:
        if self.next_color_for_bg:
            return dataclasses.replace(self, bg=color, next_color_for_bg=False)
        return dataclasses.replace(self, fg=color)


StyleExtension: TypeAlias = str | RgbTuple | StyleBuilder
