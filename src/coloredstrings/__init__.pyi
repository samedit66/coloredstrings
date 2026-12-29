from collections.abc import Mapping
from typing import overload

from . import ansi_conversions as ansi_conversions
from . import color_support as color_support
from . import style_builder as style_builder
from . import stylize as stylize
from . import types as types
from . import utils as utils
from ._mode import ColorMode as ColorMode
from .style_builder import (
    RgbTuple,
    StyleExtension,
    _NamedColor,
    _Theme,
)
from .style_builder import (
    StyleBuilder as StyleBuilder,
)
from .utils import strip_ansi as strip_ansi

__all__: list[str]
_DEFAULT_MODE: ColorMode
_PURE_PYTHON: bool

style: StyleBuilder

def color_mode(mode: ColorMode) -> StyleBuilder: ...
def color256(index: int) -> StyleBuilder:
    """Select an ANSI palette index from 0 to 255."""

def link(url: str) -> StyleBuilder: ...
def extend(
    style_dict: Mapping[str, StyleExtension] | None = None, **styles: StyleExtension
) -> _Theme:
    """Return a style with dynamically named theme entries."""

# BEGIN generated styles
@overload
def rgb(color: int, g: int, b: int) -> StyleBuilder:
    """Select a CSS color, hex string, tuple or three RGB channels."""

@overload
def rgb(color: _NamedColor) -> StyleBuilder:
    """Select a CSS color, hex string, tuple or three RGB channels."""

@overload
def rgb(
    color: str | RgbTuple, g: int | None = None, b: int | None = None
) -> StyleBuilder:
    """Select a CSS color, hex string, tuple or three RGB channels."""

aliceblue: StyleBuilder
"""#F0F8FF · RGB(240, 248, 255). Use .on.aliceblue for background."""
antiquewhite: StyleBuilder
"""#FAEBD7 · RGB(250, 235, 215). Use .on.antiquewhite for background."""
aqua: StyleBuilder
"""#00FFFF · RGB(0, 255, 255). Use .on.aqua for background."""
aquamarine: StyleBuilder
"""#7FFFD4 · RGB(127, 255, 212). Use .on.aquamarine for background."""
azure: StyleBuilder
"""#F0FFFF · RGB(240, 255, 255). Use .on.azure for background."""
beige: StyleBuilder
"""#F5F5DC · RGB(245, 245, 220). Use .on.beige for background."""
bisque: StyleBuilder
"""#FFE4C4 · RGB(255, 228, 196). Use .on.bisque for background."""
black: StyleBuilder
"""Terminal black. ANSI 30 foreground, 40 background."""
blanchedalmond: StyleBuilder
"""#FFEBCD · RGB(255, 235, 205). Use .on.blanchedalmond for background."""
blink: StyleBuilder
"""Slow blink (ANSI 5)."""
blue: StyleBuilder
"""Terminal blue. ANSI 34 foreground, 44 background."""
blueviolet: StyleBuilder
"""#8A2BE2 · RGB(138, 43, 226). Use .on.blueviolet for background."""
bold: StyleBuilder
"""Bold (ANSI 1)."""
bright_black: StyleBuilder
"""Terminal bright black. ANSI 90 foreground, 100 background."""
bright_blue: StyleBuilder
"""Terminal bright blue. ANSI 94 foreground, 104 background."""
bright_cyan: StyleBuilder
"""Terminal bright cyan. ANSI 96 foreground, 106 background."""
bright_green: StyleBuilder
"""Terminal bright green. ANSI 92 foreground, 102 background."""
bright_magenta: StyleBuilder
"""Terminal bright magenta. ANSI 95 foreground, 105 background."""
bright_red: StyleBuilder
"""Terminal bright red. ANSI 91 foreground, 101 background."""
bright_white: StyleBuilder
"""Terminal bright white. ANSI 97 foreground, 107 background."""
bright_yellow: StyleBuilder
"""Terminal bright yellow. ANSI 93 foreground, 103 background."""
brown: StyleBuilder
"""#A52A2A · RGB(165, 42, 42). Use .on.brown for background."""
burlywood: StyleBuilder
"""#DEB887 · RGB(222, 184, 135). Use .on.burlywood for background."""
cadetblue: StyleBuilder
"""#5F9EA0 · RGB(95, 158, 160). Use .on.cadetblue for background."""
chartreuse: StyleBuilder
"""#7FFF00 · RGB(127, 255, 0). Use .on.chartreuse for background."""
chocolate: StyleBuilder
"""#D2691E · RGB(210, 105, 30). Use .on.chocolate for background."""
circle: StyleBuilder
"""Encircle (ANSI 52)."""
concealed: StyleBuilder
"""Hidden (ANSI 8)."""
coral: StyleBuilder
"""#FF7F50 · RGB(255, 127, 80). Use .on.coral for background."""
cornflowerblue: StyleBuilder
"""#6495ED · RGB(100, 149, 237). Use .on.cornflowerblue for background."""
cornsilk: StyleBuilder
"""#FFF8DC · RGB(255, 248, 220). Use .on.cornsilk for background."""
crimson: StyleBuilder
"""#DC143C · RGB(220, 20, 60). Use .on.crimson for background."""
cyan: StyleBuilder
"""Terminal cyan. ANSI 36 foreground, 46 background."""
dark: StyleBuilder
"""Dim (ANSI 2)."""
darkblue: StyleBuilder
"""#00008B · RGB(0, 0, 139). Use .on.darkblue for background."""
darkcyan: StyleBuilder
"""#008B8B · RGB(0, 139, 139). Use .on.darkcyan for background."""
darkgoldenrod: StyleBuilder
"""#B8860B · RGB(184, 134, 11). Use .on.darkgoldenrod for background."""
darkgray: StyleBuilder
"""#A9A9A9 · RGB(169, 169, 169). Use .on.darkgray for background."""
darkgreen: StyleBuilder
"""#006400 · RGB(0, 100, 0). Use .on.darkgreen for background."""
darkgrey: StyleBuilder
"""#A9A9A9 · RGB(169, 169, 169). Use .on.darkgrey for background."""
darkkhaki: StyleBuilder
"""#BDB76B · RGB(189, 183, 107). Use .on.darkkhaki for background."""
darkmagenta: StyleBuilder
"""#8B008B · RGB(139, 0, 139). Use .on.darkmagenta for background."""
darkolivegreen: StyleBuilder
"""#556B2F · RGB(85, 107, 47). Use .on.darkolivegreen for background."""
darkorange: StyleBuilder
"""#FF8C00 · RGB(255, 140, 0). Use .on.darkorange for background."""
darkorchid: StyleBuilder
"""#9932CC · RGB(153, 50, 204). Use .on.darkorchid for background."""
darkred: StyleBuilder
"""#8B0000 · RGB(139, 0, 0). Use .on.darkred for background."""
darksalmon: StyleBuilder
"""#E9967A · RGB(233, 150, 122). Use .on.darksalmon for background."""
darkseagreen: StyleBuilder
"""#8FBC8F · RGB(143, 188, 143). Use .on.darkseagreen for background."""
darkslateblue: StyleBuilder
"""#483D8B · RGB(72, 61, 139). Use .on.darkslateblue for background."""
darkslategray: StyleBuilder
"""#2F4F4F · RGB(47, 79, 79). Use .on.darkslategray for background."""
darkslategrey: StyleBuilder
"""#2F4F4F · RGB(47, 79, 79). Use .on.darkslategrey for background."""
darkturquoise: StyleBuilder
"""#00CED1 · RGB(0, 206, 209). Use .on.darkturquoise for background."""
darkviolet: StyleBuilder
"""#9400D3 · RGB(148, 0, 211). Use .on.darkviolet for background."""
deeppink: StyleBuilder
"""#FF1493 · RGB(255, 20, 147). Use .on.deeppink for background."""
deepskyblue: StyleBuilder
"""#00BFFF · RGB(0, 191, 255). Use .on.deepskyblue for background."""
dim: StyleBuilder
"""Dim (ANSI 2)."""
dimgray: StyleBuilder
"""#696969 · RGB(105, 105, 105). Use .on.dimgray for background."""
dimgrey: StyleBuilder
"""#696969 · RGB(105, 105, 105). Use .on.dimgrey for background."""
dodgerblue: StyleBuilder
"""#1E90FF · RGB(30, 144, 255). Use .on.dodgerblue for background."""
double_underline: StyleBuilder
"""Double underline (ANSI 21)."""
encircle: StyleBuilder
"""Encircle (ANSI 52)."""
faint: StyleBuilder
"""Dim (ANSI 2)."""
firebrick: StyleBuilder
"""#B22222 · RGB(178, 34, 34). Use .on.firebrick for background."""
floralwhite: StyleBuilder
"""#FFFAF0 · RGB(255, 250, 240). Use .on.floralwhite for background."""
forestgreen: StyleBuilder
"""#228B22 · RGB(34, 139, 34). Use .on.forestgreen for background."""
framed: StyleBuilder
"""Framed (ANSI 51)."""
fuchsia: StyleBuilder
"""#FF00FF · RGB(255, 0, 255). Use .on.fuchsia for background."""
gainsboro: StyleBuilder
"""#DCDCDC · RGB(220, 220, 220). Use .on.gainsboro for background."""
ghostwhite: StyleBuilder
"""#F8F8FF · RGB(248, 248, 255). Use .on.ghostwhite for background."""
gold: StyleBuilder
"""#FFD700 · RGB(255, 215, 0). Use .on.gold for background."""
goldenrod: StyleBuilder
"""#DAA520 · RGB(218, 165, 32). Use .on.goldenrod for background."""
gray: StyleBuilder
"""Terminal bright black. ANSI 90 foreground, 100 background."""
green: StyleBuilder
"""Terminal green. ANSI 32 foreground, 42 background."""
greenyellow: StyleBuilder
"""#ADFF2F · RGB(173, 255, 47). Use .on.greenyellow for background."""
grey: StyleBuilder
"""Terminal bright black. ANSI 90 foreground, 100 background."""
hidden: StyleBuilder
"""Hidden (ANSI 8)."""
honeydew: StyleBuilder
"""#F0FFF0 · RGB(240, 255, 240). Use .on.honeydew for background."""
hotpink: StyleBuilder
"""#FF69B4 · RGB(255, 105, 180). Use .on.hotpink for background."""
indianred: StyleBuilder
"""#CD5C5C · RGB(205, 92, 92). Use .on.indianred for background."""
indigo: StyleBuilder
"""#4B0082 · RGB(75, 0, 130). Use .on.indigo for background."""
inverse: StyleBuilder
"""Inverse (ANSI 7)."""
italic: StyleBuilder
"""Italic (ANSI 3)."""
ivory: StyleBuilder
"""#FFFFF0 · RGB(255, 255, 240). Use .on.ivory for background."""
khaki: StyleBuilder
"""#F0E68C · RGB(240, 230, 140). Use .on.khaki for background."""
lavender: StyleBuilder
"""#E6E6FA · RGB(230, 230, 250). Use .on.lavender for background."""
lavenderblush: StyleBuilder
"""#FFF0F5 · RGB(255, 240, 245). Use .on.lavenderblush for background."""
lawngreen: StyleBuilder
"""#7CFC00 · RGB(124, 252, 0). Use .on.lawngreen for background."""
lemonchiffon: StyleBuilder
"""#FFFACD · RGB(255, 250, 205). Use .on.lemonchiffon for background."""
lightblue: StyleBuilder
"""#ADD8E6 · RGB(173, 216, 230). Use .on.lightblue for background."""
lightcoral: StyleBuilder
"""#F08080 · RGB(240, 128, 128). Use .on.lightcoral for background."""
lightcyan: StyleBuilder
"""#E0FFFF · RGB(224, 255, 255). Use .on.lightcyan for background."""
lightgoldenrodyellow: StyleBuilder
"""#FAFAD2 · RGB(250, 250, 210). Use .on.lightgoldenrodyellow for background."""
lightgray: StyleBuilder
"""#D3D3D3 · RGB(211, 211, 211). Use .on.lightgray for background."""
lightgreen: StyleBuilder
"""#90EE90 · RGB(144, 238, 144). Use .on.lightgreen for background."""
lightgrey: StyleBuilder
"""#D3D3D3 · RGB(211, 211, 211). Use .on.lightgrey for background."""
lightpink: StyleBuilder
"""#FFB6C1 · RGB(255, 182, 193). Use .on.lightpink for background."""
lightsalmon: StyleBuilder
"""#FFA07A · RGB(255, 160, 122). Use .on.lightsalmon for background."""
lightseagreen: StyleBuilder
"""#20B2AA · RGB(32, 178, 170). Use .on.lightseagreen for background."""
lightskyblue: StyleBuilder
"""#87CEFA · RGB(135, 206, 250). Use .on.lightskyblue for background."""
lightslategray: StyleBuilder
"""#778899 · RGB(119, 136, 153). Use .on.lightslategray for background."""
lightslategrey: StyleBuilder
"""#778899 · RGB(119, 136, 153). Use .on.lightslategrey for background."""
lightsteelblue: StyleBuilder
"""#B0C4DE · RGB(176, 196, 222). Use .on.lightsteelblue for background."""
lightyellow: StyleBuilder
"""#FFFFE0 · RGB(255, 255, 224). Use .on.lightyellow for background."""
lime: StyleBuilder
"""#00FF00 · RGB(0, 255, 0). Use .on.lime for background."""
limegreen: StyleBuilder
"""#32CD32 · RGB(50, 205, 50). Use .on.limegreen for background."""
linen: StyleBuilder
"""#FAF0E6 · RGB(250, 240, 230). Use .on.linen for background."""
magenta: StyleBuilder
"""Terminal magenta. ANSI 35 foreground, 45 background."""
maroon: StyleBuilder
"""#800000 · RGB(128, 0, 0). Use .on.maroon for background."""
mediumaquamarine: StyleBuilder
"""#66CDAA · RGB(102, 205, 170). Use .on.mediumaquamarine for background."""
mediumblue: StyleBuilder
"""#0000CD · RGB(0, 0, 205). Use .on.mediumblue for background."""
mediumorchid: StyleBuilder
"""#BA55D3 · RGB(186, 85, 211). Use .on.mediumorchid for background."""
mediumpurple: StyleBuilder
"""#9370DB · RGB(147, 112, 219). Use .on.mediumpurple for background."""
mediumseagreen: StyleBuilder
"""#3CB371 · RGB(60, 179, 113). Use .on.mediumseagreen for background."""
mediumslateblue: StyleBuilder
"""#7B68EE · RGB(123, 104, 238). Use .on.mediumslateblue for background."""
mediumspringgreen: StyleBuilder
"""#00FA9A · RGB(0, 250, 154). Use .on.mediumspringgreen for background."""
mediumturquoise: StyleBuilder
"""#48D1CC · RGB(72, 209, 204). Use .on.mediumturquoise for background."""
mediumvioletred: StyleBuilder
"""#C71585 · RGB(199, 21, 133). Use .on.mediumvioletred for background."""
midnightblue: StyleBuilder
"""#191970 · RGB(25, 25, 112). Use .on.midnightblue for background."""
mintcream: StyleBuilder
"""#F5FFFA · RGB(245, 255, 250). Use .on.mintcream for background."""
mistyrose: StyleBuilder
"""#FFE4E1 · RGB(255, 228, 225). Use .on.mistyrose for background."""
moccasin: StyleBuilder
"""#FFE4B5 · RGB(255, 228, 181). Use .on.moccasin for background."""
navajowhite: StyleBuilder
"""#FFDEAD · RGB(255, 222, 173). Use .on.navajowhite for background."""
navy: StyleBuilder
"""#000080 · RGB(0, 0, 128). Use .on.navy for background."""
oldlace: StyleBuilder
"""#FDF5E6 · RGB(253, 245, 230). Use .on.oldlace for background."""
olive: StyleBuilder
"""#808000 · RGB(128, 128, 0). Use .on.olive for background."""
olivedrab: StyleBuilder
"""#6B8E23 · RGB(107, 142, 35). Use .on.olivedrab for background."""
on: StyleBuilder
"""Apply the next color to the background."""
orange: StyleBuilder
"""#FFA500 · RGB(255, 165, 0). Use .on.orange for background."""
orangered: StyleBuilder
"""#FF4500 · RGB(255, 69, 0). Use .on.orangered for background."""
orchid: StyleBuilder
"""#DA70D6 · RGB(218, 112, 214). Use .on.orchid for background."""
overline: StyleBuilder
"""Overline (ANSI 53)."""
palegoldenrod: StyleBuilder
"""#EEE8AA · RGB(238, 232, 170). Use .on.palegoldenrod for background."""
palegreen: StyleBuilder
"""#98FB98 · RGB(152, 251, 152). Use .on.palegreen for background."""
paleturquoise: StyleBuilder
"""#AFEEEE · RGB(175, 238, 238). Use .on.paleturquoise for background."""
palevioletred: StyleBuilder
"""#DB7093 · RGB(219, 112, 147). Use .on.palevioletred for background."""
papayawhip: StyleBuilder
"""#FFEFD5 · RGB(255, 239, 213). Use .on.papayawhip for background."""
peachpuff: StyleBuilder
"""#FFDAB9 · RGB(255, 218, 185). Use .on.peachpuff for background."""
peru: StyleBuilder
"""#CD853F · RGB(205, 133, 63). Use .on.peru for background."""
pink: StyleBuilder
"""#FFC0CB · RGB(255, 192, 203). Use .on.pink for background."""
plum: StyleBuilder
"""#DDA0DD · RGB(221, 160, 221). Use .on.plum for background."""
powderblue: StyleBuilder
"""#B0E0E6 · RGB(176, 224, 230). Use .on.powderblue for background."""
purple: StyleBuilder
"""#800080 · RGB(128, 0, 128). Use .on.purple for background."""
rapid_blink: StyleBuilder
"""Rapid blink (ANSI 6)."""
rebeccapurple: StyleBuilder
"""#663399 · RGB(102, 51, 153). Use .on.rebeccapurple for background."""
red: StyleBuilder
"""Terminal red. ANSI 31 foreground, 41 background."""
reset: StyleBuilder
"""Reset (ANSI 0)."""
reverse: StyleBuilder
"""Inverse (ANSI 7)."""
rosybrown: StyleBuilder
"""#BC8F8F · RGB(188, 143, 143). Use .on.rosybrown for background."""
royalblue: StyleBuilder
"""#4169E1 · RGB(65, 105, 225). Use .on.royalblue for background."""
saddlebrown: StyleBuilder
"""#8B4513 · RGB(139, 69, 19). Use .on.saddlebrown for background."""
salmon: StyleBuilder
"""#FA8072 · RGB(250, 128, 114). Use .on.salmon for background."""
sandybrown: StyleBuilder
"""#F4A460 · RGB(244, 164, 96). Use .on.sandybrown for background."""
seagreen: StyleBuilder
"""#2E8B57 · RGB(46, 139, 87). Use .on.seagreen for background."""
seashell: StyleBuilder
"""#FFF5EE · RGB(255, 245, 238). Use .on.seashell for background."""
sienna: StyleBuilder
"""#A0522D · RGB(160, 82, 45). Use .on.sienna for background."""
silver: StyleBuilder
"""#C0C0C0 · RGB(192, 192, 192). Use .on.silver for background."""
skyblue: StyleBuilder
"""#87CEEB · RGB(135, 206, 235). Use .on.skyblue for background."""
slateblue: StyleBuilder
"""#6A5ACD · RGB(106, 90, 205). Use .on.slateblue for background."""
slategray: StyleBuilder
"""#708090 · RGB(112, 128, 144). Use .on.slategray for background."""
slategrey: StyleBuilder
"""#708090 · RGB(112, 128, 144). Use .on.slategrey for background."""
slow_blink: StyleBuilder
"""Slow blink (ANSI 5)."""
snow: StyleBuilder
"""#FFFAFA · RGB(255, 250, 250). Use .on.snow for background."""
springgreen: StyleBuilder
"""#00FF7F · RGB(0, 255, 127). Use .on.springgreen for background."""
steelblue: StyleBuilder
"""#4682B4 · RGB(70, 130, 180). Use .on.steelblue for background."""
strike: StyleBuilder
"""Strike (ANSI 9)."""
strikethrough: StyleBuilder
"""Strike (ANSI 9)."""
tan: StyleBuilder
"""#D2B48C · RGB(210, 180, 140). Use .on.tan for background."""
teal: StyleBuilder
"""#008080 · RGB(0, 128, 128). Use .on.teal for background."""
thistle: StyleBuilder
"""#D8BFD8 · RGB(216, 191, 216). Use .on.thistle for background."""
tomato: StyleBuilder
"""#FF6347 · RGB(255, 99, 71). Use .on.tomato for background."""
turquoise: StyleBuilder
"""#40E0D0 · RGB(64, 224, 208). Use .on.turquoise for background."""
underline: StyleBuilder
"""Underline (ANSI 4)."""
violet: StyleBuilder
"""#EE82EE · RGB(238, 130, 238). Use .on.violet for background."""
visible: StyleBuilder
"""Hide the entire string when colors are disabled."""
wheat: StyleBuilder
"""#F5DEB3 · RGB(245, 222, 179). Use .on.wheat for background."""
white: StyleBuilder
"""Terminal white. ANSI 37 foreground, 47 background."""
whitesmoke: StyleBuilder
"""#F5F5F5 · RGB(245, 245, 245). Use .on.whitesmoke for background."""
yellow: StyleBuilder
"""Terminal yellow. ANSI 33 foreground, 43 background."""
yellowgreen: StyleBuilder
"""#9ACD32 · RGB(154, 205, 50). Use .on.yellowgreen for background."""
# END generated styles
