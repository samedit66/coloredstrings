import enum


class ColorMode(enum.IntEnum):
    # Keep the original public path for pickles and introspection.
    __module__ = "coloredstrings.types"
    NO_COLOR = 0
    ANSI_16 = 1
    EXTENDED_256 = 2
    TRUE_COLOR = 3
