"""Colorama string constants only. Stream conversion is out of scope."""

from ._ansi import BG, FG, RESET, sgr


class Fore:
    BLACK = sgr(FG["black"])
    RED = sgr(FG["red"])
    GREEN = sgr(FG["green"])
    YELLOW = sgr(FG["yellow"])
    BLUE = sgr(FG["blue"])
    MAGENTA = sgr(FG["magenta"])
    CYAN = sgr(FG["cyan"])
    WHITE = sgr(FG["white"])
    LIGHTBLACK_EX = sgr(FG["bright_black"])
    LIGHTRED_EX = sgr(FG["bright_red"])
    LIGHTGREEN_EX = sgr(FG["bright_green"])
    LIGHTYELLOW_EX = sgr(FG["bright_yellow"])
    LIGHTBLUE_EX = sgr(FG["bright_blue"])
    LIGHTMAGENTA_EX = sgr(FG["bright_magenta"])
    LIGHTCYAN_EX = sgr(FG["bright_cyan"])
    LIGHTWHITE_EX = sgr(FG["bright_white"])
    RESET = sgr(39)


class Back:
    BLACK = sgr(BG["black"])
    RED = sgr(BG["red"])
    GREEN = sgr(BG["green"])
    YELLOW = sgr(BG["yellow"])
    BLUE = sgr(BG["blue"])
    MAGENTA = sgr(BG["magenta"])
    CYAN = sgr(BG["cyan"])
    WHITE = sgr(BG["white"])
    LIGHTBLACK_EX = sgr(BG["bright_black"])
    LIGHTRED_EX = sgr(BG["bright_red"])
    LIGHTGREEN_EX = sgr(BG["bright_green"])
    LIGHTYELLOW_EX = sgr(BG["bright_yellow"])
    LIGHTBLUE_EX = sgr(BG["bright_blue"])
    LIGHTMAGENTA_EX = sgr(BG["bright_magenta"])
    LIGHTCYAN_EX = sgr(BG["bright_cyan"])
    LIGHTWHITE_EX = sgr(BG["bright_white"])
    RESET = sgr(49)


class Style:
    BRIGHT = sgr(1)
    DIM = sgr(2)
    NORMAL = sgr(22)
    RESET_ALL = RESET
