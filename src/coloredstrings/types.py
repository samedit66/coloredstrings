import enum

from ._checking import TYPE_CHECKING
from ._records import StyleBase as _StyleBase

if TYPE_CHECKING or _StyleBase is object:
    import dataclasses

    _frozen = dataclasses.dataclass(frozen=True)
    _Record = object
else:
    from ._records import Record as _Record
    from ._records import frozen as _frozen


from ._mode import ColorMode as ColorMode


@_frozen
class Ansi16Code(_Record):
    start: int
    end: int

    if not TYPE_CHECKING and _StyleBase is not object:

        def __init__(self, start: int, end: int) -> None:
            object.__setattr__(self, "start", start)
            object.__setattr__(self, "end", end)

        # Enum checks the values for equality while building its members.
        def __eq__(self, other: object) -> bool:
            if type(self) is not type(other):
                return NotImplemented
            return (self.start, self.end) == (other.start, other.end)

        def __hash__(self) -> int:
            return hash((self.start, self.end))


class Attribute(enum.Enum):
    """
    ANSI escape codes for text attributes.
    Support for these attributes varies across terminals.

    RESET: Widely supported.
    BOLD: Widely supported.
    DIM: Generally supported, sometimes appears as bold or not supported on older terminals.
    ITALIC: Support varies; many terminals do not render italics.
    UNDERLINE: Widely supported.
    SLOW_BLINK: Widely supported, but can be ignored or rendered as a steady color on some terminals.
    RAPID_BLINK: Less supported than slow blink, often rendered as slow blink or steady.
    INVERSE: Widely supported.
    HIDDEN: Widely supported, but some terminals might just display black text.
    STRIKE: Support varies; many terminals do not render strikethrough.
    DOUBLE_UNDERLINE: Support varies, often rendered as single underline or not at all.
    FRAMED: Support varies; less common.
    ENCIRCLE: Support varies; less common.
    OVERLINE: Support varies; less common.
    """

    RESET = Ansi16Code(0, 0)
    BOLD = Ansi16Code(1, 22)
    DIM = Ansi16Code(2, 22)
    ITALIC = Ansi16Code(3, 23)
    UNDERLINE = Ansi16Code(4, 24)
    SLOW_BLINK = Ansi16Code(5, 25)
    RAPID_BLINK = Ansi16Code(6, 25)
    INVERSE = Ansi16Code(7, 27)
    HIDDEN = Ansi16Code(8, 28)
    STRIKE = Ansi16Code(9, 29)
    DOUBLE_UNDERLINE = Ansi16Code(21, 24)
    FRAMED = Ansi16Code(51, 54)
    ENCIRCLE = Ansi16Code(52, 54)
    OVERLINE = Ansi16Code(53, 55)


FG_RESET = 39
BG_RESET = 49


class Ansi16Color(enum.Enum):
    BLACK = Ansi16Code(30, FG_RESET)
    RED = Ansi16Code(31, FG_RESET)
    GREEN = Ansi16Code(32, FG_RESET)
    YELLOW = Ansi16Code(33, FG_RESET)
    BLUE = Ansi16Code(34, FG_RESET)
    MAGENTA = Ansi16Code(35, FG_RESET)
    CYAN = Ansi16Code(36, FG_RESET)
    WHITE = Ansi16Code(37, FG_RESET)
    BRIGHT_BLACK = Ansi16Code(90, FG_RESET)
    BRIGHT_RED = Ansi16Code(91, FG_RESET)
    BRIGHT_GREEN = Ansi16Code(92, FG_RESET)
    BRIGHT_YELLOW = Ansi16Code(93, FG_RESET)
    BRIGHT_BLUE = Ansi16Code(94, FG_RESET)
    BRIGHT_MAGENTA = Ansi16Code(95, FG_RESET)
    BRIGHT_CYAN = Ansi16Code(96, FG_RESET)
    BRIGHT_WHITE = Ansi16Code(97, FG_RESET)

    def as_bg(self) -> Ansi16Code:
        return Ansi16Code(self.value.start + 10, BG_RESET)


def _validate_color_byte(value: int, name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an integer")
    if not 0 <= value <= 255:
        raise ValueError(f"{name} must be between 0 and 255, got {value}")


@_frozen
class Extended256(_Record):
    index: int

    if not TYPE_CHECKING and _StyleBase is not object:

        def __init__(self, index: int) -> None:
            object.__setattr__(self, "index", index)
            self.__post_init__()

        def __hash__(self) -> int:
            return hash((self.index,))

    def __post_init__(self) -> None:
        _validate_color_byte(self.index, "Palette index")


@_frozen
class Rgb(_Record):
    r: int
    g: int
    b: int

    if not TYPE_CHECKING and _StyleBase is not object:

        def __init__(self, r: int, g: int, b: int) -> None:
            object.__setattr__(self, "r", r)
            object.__setattr__(self, "g", g)
            object.__setattr__(self, "b", b)
            self.__post_init__()

        def __hash__(self) -> int:
            return hash((self.r, self.g, self.b))

    def __post_init__(self) -> None:
        _validate_color_byte(self.r, "Red component")
        _validate_color_byte(self.g, "Green component")
        _validate_color_byte(self.b, "Blue component")


Color = Ansi16Color | Extended256 | Rgb


@_frozen
class CodePair(_Record):
    start: str
    end: str

    if not TYPE_CHECKING and _StyleBase is not object:

        def __init__(self, start: str, end: str) -> None:
            object.__setattr__(self, "start", start)
            object.__setattr__(self, "end", end)
