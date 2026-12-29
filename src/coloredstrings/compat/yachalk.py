"""Map yachalk names to native style transitions without global mode changes."""

from ..style_builder import StyleBuilder


class _Chalk(StyleBuilder):
    __slots__ = ()

    def bg_rgb(self, r: int, g: int, b: int) -> "_Chalk":
        return self.on.rgb(r, g, b)

    def bg_hex(self, value: str) -> "_Chalk":
        return self.on.rgb(value)

    @property
    def bg_black(self) -> "_Chalk":
        return self.on.black

    @property
    def bg_black_bright(self) -> "_Chalk":
        return self.on.bright_black

    @property
    def black_bright(self) -> "_Chalk":
        return self.bright_black

    @property
    def bg_red(self) -> "_Chalk":
        return self.on.red

    @property
    def bg_red_bright(self) -> "_Chalk":
        return self.on.bright_red

    @property
    def red_bright(self) -> "_Chalk":
        return self.bright_red

    @property
    def bg_green(self) -> "_Chalk":
        return self.on.green

    @property
    def bg_green_bright(self) -> "_Chalk":
        return self.on.bright_green

    @property
    def green_bright(self) -> "_Chalk":
        return self.bright_green

    @property
    def bg_yellow(self) -> "_Chalk":
        return self.on.yellow

    @property
    def bg_yellow_bright(self) -> "_Chalk":
        return self.on.bright_yellow

    @property
    def yellow_bright(self) -> "_Chalk":
        return self.bright_yellow

    @property
    def bg_blue(self) -> "_Chalk":
        return self.on.blue

    @property
    def bg_blue_bright(self) -> "_Chalk":
        return self.on.bright_blue

    @property
    def blue_bright(self) -> "_Chalk":
        return self.bright_blue

    @property
    def bg_magenta(self) -> "_Chalk":
        return self.on.magenta

    @property
    def bg_magenta_bright(self) -> "_Chalk":
        return self.on.bright_magenta

    @property
    def magenta_bright(self) -> "_Chalk":
        return self.bright_magenta

    @property
    def bg_cyan(self) -> "_Chalk":
        return self.on.cyan

    @property
    def bg_cyan_bright(self) -> "_Chalk":
        return self.on.bright_cyan

    @property
    def cyan_bright(self) -> "_Chalk":
        return self.bright_cyan

    @property
    def bg_white(self) -> "_Chalk":
        return self.on.white

    @property
    def bg_white_bright(self) -> "_Chalk":
        return self.on.bright_white

    @property
    def white_bright(self) -> "_Chalk":
        return self.bright_white

    @property
    def bg_grey(self) -> "_Chalk":
        return self.on.grey

    @property
    def bg_gray(self) -> "_Chalk":
        return self.on.gray


chalk: _Chalk = _Chalk()
