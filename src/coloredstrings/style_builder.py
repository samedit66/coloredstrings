from __future__ import annotations

import sys
from collections.abc import Callable, Mapping
from functools import cached_property, wraps

import coloredstrings.stylize as stylize
import coloredstrings.types as types

from . import _checking as typing
from . import color_support
from ._checking import TYPE_CHECKING
from ._records import StyleBase as _StyleBase

if TYPE_CHECKING:
    from inspect import Signature
    from typing import Never, TypeVar

    _T = TypeVar("_T")

# Collect the two declarations without importing typing for named styles.
_rgb_overloads = []
if not TYPE_CHECKING and "typing" not in sys.modules:
    overload = _rgb_overloads.append
else:
    from typing import overload

if TYPE_CHECKING or _StyleBase is object:
    import dataclasses
    from dataclasses import replace

    _Base = object
    _frozen = dataclasses.dataclass(frozen=True)
else:
    from ._records import Factory, Record, Transition, builder_type
    from ._records import frozen as _frozen

    class _Base(Record, _StyleBase):
        __slots__ = ()

    def replace(obj: StyleBuilder, **changes: object) -> StyleBuilder:
        # Only the concrete type has exactly these fields. Leave subclass
        # initialization and any additional fields to dataclasses.replace.
        if type(obj) is StyleBuilder:
            fields = {name: getattr(obj, name) for name in StyleBuilder.__match_args__}
            fields.update(changes)
            return StyleBuilder(**fields)
        from dataclasses import replace as clone

        return clone(obj, **changes)


RgbTuple = tuple[int, int, int]


if TYPE_CHECKING:
    _style_property = property

    class _NamedStyle:
        @overload
        def __get__(self, instance: None, owner: type[StyleBuilder]) -> property: ...
        @overload
        def __get__(
            self, instance: StyleBuilder, owner: type[StyleBuilder]
        ) -> StyleBuilder: ...
        def __set__(self, instance: StyleBuilder, value: Never) -> Never: ...

    def _named_style(value: types.Attribute | types.Ansi16Color) -> _NamedStyle: ...

else:

    def _style_property(build: Callable[[StyleBuilder], StyleBuilder]) -> property:
        # Keep one transition per property. Caching children on their parents
        # would retain arbitrarily long chains rooted at a module-level style.
        cache: list[tuple[StyleBuilder, StyleBuilder] | None] = [None]

        @wraps(build)
        def get(parent: StyleBuilder) -> StyleBuilder:
            cached = cache[0]
            if cached is not None and cached[0] is parent:
                return cached[1]
            child = build(parent)
            if parent.url is None and not parent.extensions:
                cache[0] = parent, child
            return child

        if _StyleBase is not object:
            return Transition(property(get), cache)
        return property(get)

    def _named_style(value: types.Attribute | types.Ansi16Color) -> property:
        if isinstance(value, types.Attribute):
            # Reuse the immutable singleton on the first attribute in a chain.
            addition = (value,)
            singleton = frozenset(addition)

            def build(self: StyleBuilder) -> StyleBuilder:
                attrs = self.attrs.union(addition) if self.attrs else singleton
                return self._derive(self.fg, self.bg, attrs, self.next_color_for_bg)
        else:

            def build(self: StyleBuilder) -> StyleBuilder:
                return self._with_color(value)

        # Match the original property getter signatures under inspect.
        build.__annotations__.pop("self", None)
        build.__name__ = (
            "blink" if value is types.Attribute.SLOW_BLINK else value.name.lower()
        )
        build.__qualname__ = f"StyleBuilder.{build.__name__}"
        return _style_property(build)


class _CallSignature:
    """Expose the Python keyword arguments on native callable instances."""

    def __get__(
        self, instance: StyleBuilder | None, owner: type[StyleBuilder]
    ) -> Signature | None:
        if instance is None:
            return None
        from inspect import signature

        return signature(instance._call_python)


def _concrete_builder(cls: type[_T]) -> type[_T]:
    if TYPE_CHECKING or _StyleBase is object:
        return cls
    # The vectorcall slot must live on the final type. Move field declarations
    # there so dataclasses can generate methods for the concrete type.
    # The generated dataclass initializer uses None as its return annotation.
    cls.__init__.__annotations__["return"] = None
    cls.__name__ = cls.__qualname__ = "_BuilderFields"
    concrete = builder_type(cls)
    concrete.__annotations__ = cls.__annotations__
    for name in cls.__annotations__:
        setattr(concrete, name, vars(cls)[name])
        delattr(cls, name)
    return concrete


@_frozen
@_concrete_builder
class StyleBuilder(_Base):
    fg: types.Color | None = None
    """Foreground color."""

    bg: types.Color | None = None
    """Background color."""

    attrs: frozenset[types.Attribute] = (
        dataclasses.field(default_factory=frozenset)
        if TYPE_CHECKING or _StyleBase is object
        else Factory(frozenset)
    )
    """Styling attributes (bold, italic, etc.)."""

    next_color_for_bg: bool = False
    """Whether the next `color` method should be treated as setting the background color."""

    mode: types.ColorMode = (
        dataclasses.field(default_factory=color_support.detect_color_support)
        if TYPE_CHECKING or _StyleBase is object
        else Factory(color_support.detect_color_support)
    )
    """Color mode."""

    only_visible_if_colors_enabled: bool = False
    """Used for `visible` style: whether the text should be replaced with an empty string when colors are not available."""

    extensions: dict[str, StyleExtension] = (
        dataclasses.field(default_factory=dict)
        if TYPE_CHECKING or _StyleBase is object
        else Factory(dict)
    )
    """User-defined extension styles."""

    url: str | None = None
    """URL address for `link` style."""

    if not TYPE_CHECKING and _StyleBase is not object:

        def __init__(
            self,
            fg: types.Color | None = None,
            bg: types.Color | None = None,
            attrs: frozenset[types.Attribute] = attrs,
            next_color_for_bg: bool = False,
            mode: types.ColorMode = mode,
            only_visible_if_colors_enabled: bool = False,
            extensions: dict[str, StyleExtension] = extensions,
            url: str | None = None,
        ) -> None:
            self.__dict__.update(
                fg=fg,
                bg=bg,
                attrs=frozenset() if isinstance(attrs, Factory) else attrs,
                next_color_for_bg=next_color_for_bg,
                mode=color_support.detect_color_support()
                if isinstance(mode, Factory)
                else mode,
                only_visible_if_colors_enabled=only_visible_if_colors_enabled,
                extensions={} if isinstance(extensions, Factory) else extensions,
                url=url,
            )

    @classmethod
    def for_stream(cls, stream: typing.TextIO) -> StyleBuilder:
        """Create styles using the color mode detected for this output stream."""
        return cls(mode=color_support.detect_color_support(stream))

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

    if TYPE_CHECKING or _StyleBase is object:
        __call__ = _call_python
    else:
        __signature__ = _CallSignature()

    @cached_property
    def _codes(self) -> stylize._StyleCodes | None:
        if self.mode == types.ColorMode.NO_COLOR:
            return None
        return stylize._compile(self.mode, self.fg, self.bg, self.attrs, self.url)

    def color_mode(self, mode: types.ColorMode) -> StyleBuilder:
        return replace(self, mode=mode)

    @_style_property
    def on(self) -> StyleBuilder:
        return self._derive(self.fg, self.bg, self.attrs, True)

    black = _named_style(types.Ansi16Color.BLACK)
    red = _named_style(types.Ansi16Color.RED)
    green = _named_style(types.Ansi16Color.GREEN)
    yellow = _named_style(types.Ansi16Color.YELLOW)
    blue = _named_style(types.Ansi16Color.BLUE)
    magenta = _named_style(types.Ansi16Color.MAGENTA)
    cyan = _named_style(types.Ansi16Color.CYAN)
    white = _named_style(types.Ansi16Color.WHITE)
    bright_black = _named_style(types.Ansi16Color.BRIGHT_BLACK)

    @property
    def gray(self) -> StyleBuilder:
        return self.bright_black

    @property
    def grey(self) -> StyleBuilder:
        return self.bright_black

    bright_red = _named_style(types.Ansi16Color.BRIGHT_RED)
    bright_green = _named_style(types.Ansi16Color.BRIGHT_GREEN)
    bright_yellow = _named_style(types.Ansi16Color.BRIGHT_YELLOW)
    bright_blue = _named_style(types.Ansi16Color.BRIGHT_BLUE)
    bright_magenta = _named_style(types.Ansi16Color.BRIGHT_MAGENTA)
    bright_cyan = _named_style(types.Ansi16Color.BRIGHT_CYAN)
    bright_white = _named_style(types.Ansi16Color.BRIGHT_WHITE)

    def color256(self, index: int) -> StyleBuilder:
        if type(index) is not int:
            return self._with_color(types.Extended256(index))
        return _dynamic_color(self, index)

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
        if type(color) is int and type(g) is int and type(b) is int:
            key = (color, g, b)
            cached = _last_color
            if cached is not None and cached[0] is self and cached[1] == key:
                return cached[2]
            return _new_color(self, key)
        if isinstance(color, str):
            if type(color) is str:
                return _dynamic_color(self, color)
            from . import utils

            return self._with_color(utils.rgb_from_hex_or_named_color(color))
        if isinstance(color, int):
            if g is None or b is None:
                raise ValueError("You must specify 'green' and 'blue' components also")
            r = color
        elif isinstance(color, tuple):
            if len(color) != 3:
                raise ValueError("An RGB tuple must contain exactly three components")
            r, g, b = color
        else:
            raise TypeError("Expected an RGB tuple, a color string, or three integers")

        # A bool or float can compare equal to a cached integer channel.
        if type(r) is int and type(g) is int and type(b) is int:
            return _dynamic_color(self, (r, g, b))
        return self._with_color(types.Rgb(r, g, b))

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
        return replace(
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
        import warnings

        warnings.warn(
            "`hex` is deprecated. Use `rgb` instead.", DeprecationWarning, stacklevel=2
        )
        return self.rgb(color_code)

    reset = _named_style(types.Attribute.RESET)
    bold = _named_style(types.Attribute.BOLD)
    dim = _named_style(types.Attribute.DIM)

    @property
    def faint(self) -> StyleBuilder:
        return self.dim

    @property
    def dark(self) -> StyleBuilder:
        return self.dim

    italic = _named_style(types.Attribute.ITALIC)
    underline = _named_style(types.Attribute.UNDERLINE)
    blink = _named_style(types.Attribute.SLOW_BLINK)

    @property
    def slow_blink(self) -> StyleBuilder:
        return self.blink

    rapid_blink = _named_style(types.Attribute.RAPID_BLINK)
    inverse = _named_style(types.Attribute.INVERSE)

    @property
    def reverse(self) -> StyleBuilder:
        return self.inverse

    hidden = _named_style(types.Attribute.HIDDEN)

    @property
    def concealed(self) -> StyleBuilder:
        return self.hidden

    strike = _named_style(types.Attribute.STRIKE)

    @property
    def strikethrough(self) -> StyleBuilder:
        return self.strike

    framed = _named_style(types.Attribute.FRAMED)
    encircle = _named_style(types.Attribute.ENCIRCLE)

    @property
    def circle(self) -> StyleBuilder:
        return self.encircle

    overline = _named_style(types.Attribute.OVERLINE)
    double_underline = _named_style(types.Attribute.DOUBLE_UNDERLINE)

    @_style_property
    def visible(self) -> StyleBuilder:
        return replace(self, only_visible_if_colors_enabled=True)

    def link(self, url: str) -> StyleBuilder:
        return replace(self, url=url)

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
        return replace(
            self,
            extensions={
                **self.extensions,
                **(style_dict or {}),
                **styles,
            },
        )

    def _derive(
        self,
        fg: types.Color | None,
        bg: types.Color | None,
        attrs: frozenset[types.Attribute],
        next_color_for_bg: bool,
    ) -> StyleBuilder:
        # Keep subclass fields while avoiding dataclass introspection on normal chains.
        if type(self) is not StyleBuilder:
            return replace(
                self, fg=fg, bg=bg, attrs=attrs, next_color_for_bg=next_color_for_bg
            )
        if not TYPE_CHECKING and _StyleBase is not object:
            return self._derive_native(fg, bg, attrs, next_color_for_bg)
        return StyleBuilder(
            fg,
            bg,
            attrs,
            next_color_for_bg,
            self.mode,
            self.only_visible_if_colors_enabled,
            self.extensions,
            self.url,
        )

    def _with_color(self, color: types.Color) -> StyleBuilder:
        if self.next_color_for_bg:
            return self._derive(self.fg, color, self.attrs, False)
        return self._derive(color, self.bg, self.attrs, False)


if not TYPE_CHECKING and _rgb_overloads:
    # Install the original method once. Even a saved reference must work
    # with get_overloads before any subsequent access to StyleBuilder.rgb.
    class _DeferredRGB:
        def __get__(
            self, instance: StyleBuilder | None, owner: type[StyleBuilder]
        ) -> object:
            from typing import overload as register

            for declaration in _rgb_overloads:
                register(declaration)
            _rgb_overloads.clear()
            StyleBuilder.rgb = _rgb
            return _rgb.__get__(instance, owner)

    _rgb = StyleBuilder.rgb
    StyleBuilder.rgb = _DeferredRGB()

StyleExtension = str | RgbTuple | StyleBuilder


# As with named properties, retain just one transition, never a whole chain.
_ColorKey = int | str | RgbTuple
_last_color: tuple[StyleBuilder, _ColorKey, StyleBuilder] | None = None


def _dynamic_color(parent: StyleBuilder, key: _ColorKey) -> StyleBuilder:
    cached = _last_color
    if cached is not None and cached[0] is parent and cached[1] == key:
        return cached[2]
    return _new_color(parent, key)


def _new_color(parent: StyleBuilder, key: _ColorKey) -> StyleBuilder:
    global _last_color
    if isinstance(key, tuple):
        color = types.Rgb(*key)
    elif isinstance(key, str):
        from . import utils

        color = utils.rgb_from_hex_or_named_color(key)
    else:
        color = types.Extended256(key)
    child = parent._with_color(color)
    if parent.url is None and not parent.extensions and type(parent) is StyleBuilder:
        _last_color = parent, key, child
    return child
