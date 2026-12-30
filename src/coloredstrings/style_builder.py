from operator import attrgetter as _attrgetter

from . import color_support, types
from ._native import StyleBase, Transition, builder_type

RgbTuple = tuple[int, int, int]


def _alias(target):
    # Look up the target on each instance so subclass overrides still apply.
    return property(_attrgetter(target), doc=f"Alias for .{target}.")


@builder_type
class StyleBuilder(StyleBase):
    """A callable, immutable style backed by the native renderer."""

    def __init__(
        self,
        fg=None,
        bg=None,
        attrs=frozenset(),
        next_color_for_bg=False,
        mode=None,
        only_visible_if_colors_enabled=False,
        extensions=None,
        url=None,
    ):
        self._initialize(
            fg,
            bg,
            attrs,
            next_color_for_bg,
            color_support._prepare_output(color_support.detect_color_support())
            if mode is None
            else mode,
            only_visible_if_colors_enabled,
            extensions
            if extensions is None or isinstance(extensions, dict)
            else dict(extensions),
            url,
        )

    @classmethod
    def for_stream(cls, stream):
        """Create styles using the color mode detected for this output stream."""
        return cls(
            mode=color_support._prepare_output(
                color_support.detect_color_support(stream), stream
            )
        )

    def _render_args(self, *args, sep=" ", mode=None):
        """Normalize variadic calls and mode overrides before native rendering."""
        text = str(args[0]) if len(args) == 1 else sep.join(map(str, args))
        return self._render_text(text, mode)

    def color_mode(self, mode):
        return self._replace(mode=mode)

    def link(self, url):
        return self._replace(url=url)

    def extend(self, style_dict=None, **styles):
        """Merge a named theme. Keyword entries override the mapping."""
        return self._replace(
            extensions={
                **self.extensions,
                **(style_dict or {}),
                **styles,
            },
        )

    def __getattr__(self, color):
        """Resolve a theme extension or a named color in the current chain."""
        extension = self.extensions.get(color)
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

    def _with_extension(self, extension):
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

    def hex(self, color_code):
        import warnings

        warnings.warn(
            "`hex` is deprecated. Use `rgb` instead.", DeprecationWarning, stacklevel=2
        )
        return self.rgb(color_code)

    on = Transition.background()
    visible = Transition.visible()

    black = Transition.color(types.Ansi16Color.BLACK)
    red = Transition.color(types.Ansi16Color.RED)
    green = Transition.color(types.Ansi16Color.GREEN)
    yellow = Transition.color(types.Ansi16Color.YELLOW)
    blue = Transition.color(types.Ansi16Color.BLUE)
    magenta = Transition.color(types.Ansi16Color.MAGENTA)
    cyan = Transition.color(types.Ansi16Color.CYAN)
    white = Transition.color(types.Ansi16Color.WHITE)
    bright_black = Transition.color(types.Ansi16Color.BRIGHT_BLACK)
    bright_red = Transition.color(types.Ansi16Color.BRIGHT_RED)
    bright_green = Transition.color(types.Ansi16Color.BRIGHT_GREEN)
    bright_yellow = Transition.color(types.Ansi16Color.BRIGHT_YELLOW)
    bright_blue = Transition.color(types.Ansi16Color.BRIGHT_BLUE)
    bright_magenta = Transition.color(types.Ansi16Color.BRIGHT_MAGENTA)
    bright_cyan = Transition.color(types.Ansi16Color.BRIGHT_CYAN)
    bright_white = Transition.color(types.Ansi16Color.BRIGHT_WHITE)

    reset = Transition.attribute(types.Attribute.RESET)
    bold = Transition.attribute(types.Attribute.BOLD)
    dim = Transition.attribute(types.Attribute.DIM)
    italic = Transition.attribute(types.Attribute.ITALIC)
    underline = Transition.attribute(types.Attribute.UNDERLINE)
    blink = Transition.attribute(types.Attribute.SLOW_BLINK)
    rapid_blink = Transition.attribute(types.Attribute.RAPID_BLINK)
    inverse = Transition.attribute(types.Attribute.INVERSE)
    hidden = Transition.attribute(types.Attribute.HIDDEN)
    strike = Transition.attribute(types.Attribute.STRIKE)
    framed = Transition.attribute(types.Attribute.FRAMED)
    encircle = Transition.attribute(types.Attribute.ENCIRCLE)
    overline = Transition.attribute(types.Attribute.OVERLINE)
    double_underline = Transition.attribute(types.Attribute.DOUBLE_UNDERLINE)

    gray = _alias("bright_black")
    grey = _alias("bright_black")
    faint = _alias("dim")
    dark = _alias("dim")
    slow_blink = _alias("blink")
    reverse = _alias("inverse")
    concealed = _alias("hidden")
    strikethrough = _alias("strike")
    circle = _alias("encircle")


StyleExtension = str | RgbTuple | StyleBuilder
