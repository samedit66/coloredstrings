from collections.abc import Mapping
from typing import Literal, Self, TextIO, TypeAlias, overload

from . import types

RgbTuple: TypeAlias = tuple[int, int, int]
StyleExtension: TypeAlias = str | RgbTuple | StyleBuilder

# BEGIN generated colors
_NamedColor: TypeAlias = Literal[
    "aliceblue",
    "antiquewhite",
    "aqua",
    "aquamarine",
    "azure",
    "beige",
    "bisque",
    "black",
    "blanchedalmond",
    "blue",
    "blueviolet",
    "brown",
    "burlywood",
    "cadetblue",
    "chartreuse",
    "chocolate",
    "coral",
    "cornflowerblue",
    "cornsilk",
    "crimson",
    "cyan",
    "darkblue",
    "darkcyan",
    "darkgoldenrod",
    "darkgray",
    "darkgreen",
    "darkgrey",
    "darkkhaki",
    "darkmagenta",
    "darkolivegreen",
    "darkorange",
    "darkorchid",
    "darkred",
    "darksalmon",
    "darkseagreen",
    "darkslateblue",
    "darkslategray",
    "darkslategrey",
    "darkturquoise",
    "darkviolet",
    "deeppink",
    "deepskyblue",
    "dimgray",
    "dimgrey",
    "dodgerblue",
    "firebrick",
    "floralwhite",
    "forestgreen",
    "fuchsia",
    "gainsboro",
    "ghostwhite",
    "gold",
    "goldenrod",
    "gray",
    "green",
    "greenyellow",
    "grey",
    "honeydew",
    "hotpink",
    "indianred",
    "indigo",
    "ivory",
    "khaki",
    "lavender",
    "lavenderblush",
    "lawngreen",
    "lemonchiffon",
    "lightblue",
    "lightcoral",
    "lightcyan",
    "lightgoldenrodyellow",
    "lightgray",
    "lightgreen",
    "lightgrey",
    "lightpink",
    "lightsalmon",
    "lightseagreen",
    "lightskyblue",
    "lightslategray",
    "lightslategrey",
    "lightsteelblue",
    "lightyellow",
    "lime",
    "limegreen",
    "linen",
    "magenta",
    "maroon",
    "mediumaquamarine",
    "mediumblue",
    "mediumorchid",
    "mediumpurple",
    "mediumseagreen",
    "mediumslateblue",
    "mediumspringgreen",
    "mediumturquoise",
    "mediumvioletred",
    "midnightblue",
    "mintcream",
    "mistyrose",
    "moccasin",
    "navajowhite",
    "navy",
    "oldlace",
    "olive",
    "olivedrab",
    "orange",
    "orangered",
    "orchid",
    "palegoldenrod",
    "palegreen",
    "paleturquoise",
    "palevioletred",
    "papayawhip",
    "peachpuff",
    "peru",
    "pink",
    "plum",
    "powderblue",
    "purple",
    "rebeccapurple",
    "red",
    "rosybrown",
    "royalblue",
    "saddlebrown",
    "salmon",
    "sandybrown",
    "seagreen",
    "seashell",
    "sienna",
    "silver",
    "skyblue",
    "slateblue",
    "slategray",
    "slategrey",
    "snow",
    "springgreen",
    "steelblue",
    "tan",
    "teal",
    "thistle",
    "tomato",
    "turquoise",
    "violet",
    "wheat",
    "white",
    "whitesmoke",
    "yellow",
    "yellowgreen",
]
# END generated colors

class StyleBuilder:
    """Reusable terminal style. Call it to return a styled string."""

    def __init__(
        self,
        fg: types.Color | None = ...,
        bg: types.Color | None = ...,
        attrs: frozenset[types.Attribute] = ...,
        next_color_for_bg: bool = ...,
        mode: types.ColorMode = ...,
        only_visible_if_colors_enabled: bool = ...,
        extensions: dict[str, StyleExtension] = ...,
        url: str | None = ...,
    ) -> None: ...
    @property
    def fg(self) -> types.Color | None: ...
    @property
    def bg(self) -> types.Color | None: ...
    @property
    def attrs(self) -> frozenset[types.Attribute]: ...
    @property
    def next_color_for_bg(self) -> bool: ...
    @property
    def mode(self) -> types.ColorMode: ...
    @property
    def only_visible_if_colors_enabled(self) -> bool: ...
    @property
    def extensions(self) -> dict[str, StyleExtension]: ...
    @property
    def url(self) -> str | None: ...
    @classmethod
    def for_stream(cls, stream: TextIO) -> Self:
        """Detect the color mode for this stream."""
    def __call__(
        self, *args: object, sep: str = " ", mode: types.ColorMode | None = None
    ) -> str:
        """Join arguments with sep and apply this style."""
    def _call_python(
        self, *args: object, sep: str = " ", mode: types.ColorMode | None = None
    ) -> str: ...
    def color_mode(self, mode: types.ColorMode) -> Self: ...
    def color256(self, index: int) -> Self:
        """Select an ANSI palette index from 0 to 255."""
    def link(self, url: str) -> Self: ...
    def hex(self, color_code: str) -> Self:
        """Deprecated. Use rgb() instead."""
    def extend(
        self,
        style_dict: Mapping[str, StyleExtension] | None = None,
        **styles: StyleExtension,
    ) -> _Theme:
        """Return a style with dynamically named theme entries."""

    # BEGIN generated styles
    @overload
    def rgb(self, color: int, g: int, b: int) -> Self:
        """Select a CSS color, hex string, tuple or three RGB channels."""
    @overload
    def rgb(self, color: _NamedColor) -> Self:
        """Select a CSS color, hex string, tuple or three RGB channels."""
    @overload
    def rgb(
        self, color: str | RgbTuple, g: int | None = None, b: int | None = None
    ) -> Self:
        """Select a CSS color, hex string, tuple or three RGB channels."""
    @property
    def aliceblue(self) -> Self:
        """#F0F8FF · RGB(240, 248, 255). Use .on.aliceblue for background."""
    @property
    def antiquewhite(self) -> Self:
        """#FAEBD7 · RGB(250, 235, 215). Use .on.antiquewhite for background."""
    @property
    def aqua(self) -> Self:
        """#00FFFF · RGB(0, 255, 255). Use .on.aqua for background."""
    @property
    def aquamarine(self) -> Self:
        """#7FFFD4 · RGB(127, 255, 212). Use .on.aquamarine for background."""
    @property
    def azure(self) -> Self:
        """#F0FFFF · RGB(240, 255, 255). Use .on.azure for background."""
    @property
    def beige(self) -> Self:
        """#F5F5DC · RGB(245, 245, 220). Use .on.beige for background."""
    @property
    def bisque(self) -> Self:
        """#FFE4C4 · RGB(255, 228, 196). Use .on.bisque for background."""
    @property
    def black(self) -> Self:
        """Terminal black. ANSI 30 foreground, 40 background."""
    @property
    def blanchedalmond(self) -> Self:
        """#FFEBCD · RGB(255, 235, 205). Use .on.blanchedalmond for background."""
    @property
    def blink(self) -> Self:
        """Slow blink (ANSI 5)."""
    @property
    def blue(self) -> Self:
        """Terminal blue. ANSI 34 foreground, 44 background."""
    @property
    def blueviolet(self) -> Self:
        """#8A2BE2 · RGB(138, 43, 226). Use .on.blueviolet for background."""
    @property
    def bold(self) -> Self:
        """Bold (ANSI 1)."""
    @property
    def bright_black(self) -> Self:
        """Terminal bright black. ANSI 90 foreground, 100 background."""
    @property
    def bright_blue(self) -> Self:
        """Terminal bright blue. ANSI 94 foreground, 104 background."""
    @property
    def bright_cyan(self) -> Self:
        """Terminal bright cyan. ANSI 96 foreground, 106 background."""
    @property
    def bright_green(self) -> Self:
        """Terminal bright green. ANSI 92 foreground, 102 background."""
    @property
    def bright_magenta(self) -> Self:
        """Terminal bright magenta. ANSI 95 foreground, 105 background."""
    @property
    def bright_red(self) -> Self:
        """Terminal bright red. ANSI 91 foreground, 101 background."""
    @property
    def bright_white(self) -> Self:
        """Terminal bright white. ANSI 97 foreground, 107 background."""
    @property
    def bright_yellow(self) -> Self:
        """Terminal bright yellow. ANSI 93 foreground, 103 background."""
    @property
    def brown(self) -> Self:
        """#A52A2A · RGB(165, 42, 42). Use .on.brown for background."""
    @property
    def burlywood(self) -> Self:
        """#DEB887 · RGB(222, 184, 135). Use .on.burlywood for background."""
    @property
    def cadetblue(self) -> Self:
        """#5F9EA0 · RGB(95, 158, 160). Use .on.cadetblue for background."""
    @property
    def chartreuse(self) -> Self:
        """#7FFF00 · RGB(127, 255, 0). Use .on.chartreuse for background."""
    @property
    def chocolate(self) -> Self:
        """#D2691E · RGB(210, 105, 30). Use .on.chocolate for background."""
    @property
    def circle(self) -> Self:
        """Encircle (ANSI 52)."""
    @property
    def concealed(self) -> Self:
        """Hidden (ANSI 8)."""
    @property
    def coral(self) -> Self:
        """#FF7F50 · RGB(255, 127, 80). Use .on.coral for background."""
    @property
    def cornflowerblue(self) -> Self:
        """#6495ED · RGB(100, 149, 237). Use .on.cornflowerblue for background."""
    @property
    def cornsilk(self) -> Self:
        """#FFF8DC · RGB(255, 248, 220). Use .on.cornsilk for background."""
    @property
    def crimson(self) -> Self:
        """#DC143C · RGB(220, 20, 60). Use .on.crimson for background."""
    @property
    def cyan(self) -> Self:
        """Terminal cyan. ANSI 36 foreground, 46 background."""
    @property
    def dark(self) -> Self:
        """Dim (ANSI 2)."""
    @property
    def darkblue(self) -> Self:
        """#00008B · RGB(0, 0, 139). Use .on.darkblue for background."""
    @property
    def darkcyan(self) -> Self:
        """#008B8B · RGB(0, 139, 139). Use .on.darkcyan for background."""
    @property
    def darkgoldenrod(self) -> Self:
        """#B8860B · RGB(184, 134, 11). Use .on.darkgoldenrod for background."""
    @property
    def darkgray(self) -> Self:
        """#A9A9A9 · RGB(169, 169, 169). Use .on.darkgray for background."""
    @property
    def darkgreen(self) -> Self:
        """#006400 · RGB(0, 100, 0). Use .on.darkgreen for background."""
    @property
    def darkgrey(self) -> Self:
        """#A9A9A9 · RGB(169, 169, 169). Use .on.darkgrey for background."""
    @property
    def darkkhaki(self) -> Self:
        """#BDB76B · RGB(189, 183, 107). Use .on.darkkhaki for background."""
    @property
    def darkmagenta(self) -> Self:
        """#8B008B · RGB(139, 0, 139). Use .on.darkmagenta for background."""
    @property
    def darkolivegreen(self) -> Self:
        """#556B2F · RGB(85, 107, 47). Use .on.darkolivegreen for background."""
    @property
    def darkorange(self) -> Self:
        """#FF8C00 · RGB(255, 140, 0). Use .on.darkorange for background."""
    @property
    def darkorchid(self) -> Self:
        """#9932CC · RGB(153, 50, 204). Use .on.darkorchid for background."""
    @property
    def darkred(self) -> Self:
        """#8B0000 · RGB(139, 0, 0). Use .on.darkred for background."""
    @property
    def darksalmon(self) -> Self:
        """#E9967A · RGB(233, 150, 122). Use .on.darksalmon for background."""
    @property
    def darkseagreen(self) -> Self:
        """#8FBC8F · RGB(143, 188, 143). Use .on.darkseagreen for background."""
    @property
    def darkslateblue(self) -> Self:
        """#483D8B · RGB(72, 61, 139). Use .on.darkslateblue for background."""
    @property
    def darkslategray(self) -> Self:
        """#2F4F4F · RGB(47, 79, 79). Use .on.darkslategray for background."""
    @property
    def darkslategrey(self) -> Self:
        """#2F4F4F · RGB(47, 79, 79). Use .on.darkslategrey for background."""
    @property
    def darkturquoise(self) -> Self:
        """#00CED1 · RGB(0, 206, 209). Use .on.darkturquoise for background."""
    @property
    def darkviolet(self) -> Self:
        """#9400D3 · RGB(148, 0, 211). Use .on.darkviolet for background."""
    @property
    def deeppink(self) -> Self:
        """#FF1493 · RGB(255, 20, 147). Use .on.deeppink for background."""
    @property
    def deepskyblue(self) -> Self:
        """#00BFFF · RGB(0, 191, 255). Use .on.deepskyblue for background."""
    @property
    def dim(self) -> Self:
        """Dim (ANSI 2)."""
    @property
    def dimgray(self) -> Self:
        """#696969 · RGB(105, 105, 105). Use .on.dimgray for background."""
    @property
    def dimgrey(self) -> Self:
        """#696969 · RGB(105, 105, 105). Use .on.dimgrey for background."""
    @property
    def dodgerblue(self) -> Self:
        """#1E90FF · RGB(30, 144, 255). Use .on.dodgerblue for background."""
    @property
    def double_underline(self) -> Self:
        """Double underline (ANSI 21)."""
    @property
    def encircle(self) -> Self:
        """Encircle (ANSI 52)."""
    @property
    def faint(self) -> Self:
        """Dim (ANSI 2)."""
    @property
    def firebrick(self) -> Self:
        """#B22222 · RGB(178, 34, 34). Use .on.firebrick for background."""
    @property
    def floralwhite(self) -> Self:
        """#FFFAF0 · RGB(255, 250, 240). Use .on.floralwhite for background."""
    @property
    def forestgreen(self) -> Self:
        """#228B22 · RGB(34, 139, 34). Use .on.forestgreen for background."""
    @property
    def framed(self) -> Self:
        """Framed (ANSI 51)."""
    @property
    def fuchsia(self) -> Self:
        """#FF00FF · RGB(255, 0, 255). Use .on.fuchsia for background."""
    @property
    def gainsboro(self) -> Self:
        """#DCDCDC · RGB(220, 220, 220). Use .on.gainsboro for background."""
    @property
    def ghostwhite(self) -> Self:
        """#F8F8FF · RGB(248, 248, 255). Use .on.ghostwhite for background."""
    @property
    def gold(self) -> Self:
        """#FFD700 · RGB(255, 215, 0). Use .on.gold for background."""
    @property
    def goldenrod(self) -> Self:
        """#DAA520 · RGB(218, 165, 32). Use .on.goldenrod for background."""
    @property
    def gray(self) -> Self:
        """Terminal bright black. ANSI 90 foreground, 100 background."""
    @property
    def green(self) -> Self:
        """Terminal green. ANSI 32 foreground, 42 background."""
    @property
    def greenyellow(self) -> Self:
        """#ADFF2F · RGB(173, 255, 47). Use .on.greenyellow for background."""
    @property
    def grey(self) -> Self:
        """Terminal bright black. ANSI 90 foreground, 100 background."""
    @property
    def hidden(self) -> Self:
        """Hidden (ANSI 8)."""
    @property
    def honeydew(self) -> Self:
        """#F0FFF0 · RGB(240, 255, 240). Use .on.honeydew for background."""
    @property
    def hotpink(self) -> Self:
        """#FF69B4 · RGB(255, 105, 180). Use .on.hotpink for background."""
    @property
    def indianred(self) -> Self:
        """#CD5C5C · RGB(205, 92, 92). Use .on.indianred for background."""
    @property
    def indigo(self) -> Self:
        """#4B0082 · RGB(75, 0, 130). Use .on.indigo for background."""
    @property
    def inverse(self) -> Self:
        """Inverse (ANSI 7)."""
    @property
    def italic(self) -> Self:
        """Italic (ANSI 3)."""
    @property
    def ivory(self) -> Self:
        """#FFFFF0 · RGB(255, 255, 240). Use .on.ivory for background."""
    @property
    def khaki(self) -> Self:
        """#F0E68C · RGB(240, 230, 140). Use .on.khaki for background."""
    @property
    def lavender(self) -> Self:
        """#E6E6FA · RGB(230, 230, 250). Use .on.lavender for background."""
    @property
    def lavenderblush(self) -> Self:
        """#FFF0F5 · RGB(255, 240, 245). Use .on.lavenderblush for background."""
    @property
    def lawngreen(self) -> Self:
        """#7CFC00 · RGB(124, 252, 0). Use .on.lawngreen for background."""
    @property
    def lemonchiffon(self) -> Self:
        """#FFFACD · RGB(255, 250, 205). Use .on.lemonchiffon for background."""
    @property
    def lightblue(self) -> Self:
        """#ADD8E6 · RGB(173, 216, 230). Use .on.lightblue for background."""
    @property
    def lightcoral(self) -> Self:
        """#F08080 · RGB(240, 128, 128). Use .on.lightcoral for background."""
    @property
    def lightcyan(self) -> Self:
        """#E0FFFF · RGB(224, 255, 255). Use .on.lightcyan for background."""
    @property
    def lightgoldenrodyellow(self) -> Self:
        """#FAFAD2 · RGB(250, 250, 210). Use .on.lightgoldenrodyellow for background."""
    @property
    def lightgray(self) -> Self:
        """#D3D3D3 · RGB(211, 211, 211). Use .on.lightgray for background."""
    @property
    def lightgreen(self) -> Self:
        """#90EE90 · RGB(144, 238, 144). Use .on.lightgreen for background."""
    @property
    def lightgrey(self) -> Self:
        """#D3D3D3 · RGB(211, 211, 211). Use .on.lightgrey for background."""
    @property
    def lightpink(self) -> Self:
        """#FFB6C1 · RGB(255, 182, 193). Use .on.lightpink for background."""
    @property
    def lightsalmon(self) -> Self:
        """#FFA07A · RGB(255, 160, 122). Use .on.lightsalmon for background."""
    @property
    def lightseagreen(self) -> Self:
        """#20B2AA · RGB(32, 178, 170). Use .on.lightseagreen for background."""
    @property
    def lightskyblue(self) -> Self:
        """#87CEFA · RGB(135, 206, 250). Use .on.lightskyblue for background."""
    @property
    def lightslategray(self) -> Self:
        """#778899 · RGB(119, 136, 153). Use .on.lightslategray for background."""
    @property
    def lightslategrey(self) -> Self:
        """#778899 · RGB(119, 136, 153). Use .on.lightslategrey for background."""
    @property
    def lightsteelblue(self) -> Self:
        """#B0C4DE · RGB(176, 196, 222). Use .on.lightsteelblue for background."""
    @property
    def lightyellow(self) -> Self:
        """#FFFFE0 · RGB(255, 255, 224). Use .on.lightyellow for background."""
    @property
    def lime(self) -> Self:
        """#00FF00 · RGB(0, 255, 0). Use .on.lime for background."""
    @property
    def limegreen(self) -> Self:
        """#32CD32 · RGB(50, 205, 50). Use .on.limegreen for background."""
    @property
    def linen(self) -> Self:
        """#FAF0E6 · RGB(250, 240, 230). Use .on.linen for background."""
    @property
    def magenta(self) -> Self:
        """Terminal magenta. ANSI 35 foreground, 45 background."""
    @property
    def maroon(self) -> Self:
        """#800000 · RGB(128, 0, 0). Use .on.maroon for background."""
    @property
    def mediumaquamarine(self) -> Self:
        """#66CDAA · RGB(102, 205, 170). Use .on.mediumaquamarine for background."""
    @property
    def mediumblue(self) -> Self:
        """#0000CD · RGB(0, 0, 205). Use .on.mediumblue for background."""
    @property
    def mediumorchid(self) -> Self:
        """#BA55D3 · RGB(186, 85, 211). Use .on.mediumorchid for background."""
    @property
    def mediumpurple(self) -> Self:
        """#9370DB · RGB(147, 112, 219). Use .on.mediumpurple for background."""
    @property
    def mediumseagreen(self) -> Self:
        """#3CB371 · RGB(60, 179, 113). Use .on.mediumseagreen for background."""
    @property
    def mediumslateblue(self) -> Self:
        """#7B68EE · RGB(123, 104, 238). Use .on.mediumslateblue for background."""
    @property
    def mediumspringgreen(self) -> Self:
        """#00FA9A · RGB(0, 250, 154). Use .on.mediumspringgreen for background."""
    @property
    def mediumturquoise(self) -> Self:
        """#48D1CC · RGB(72, 209, 204). Use .on.mediumturquoise for background."""
    @property
    def mediumvioletred(self) -> Self:
        """#C71585 · RGB(199, 21, 133). Use .on.mediumvioletred for background."""
    @property
    def midnightblue(self) -> Self:
        """#191970 · RGB(25, 25, 112). Use .on.midnightblue for background."""
    @property
    def mintcream(self) -> Self:
        """#F5FFFA · RGB(245, 255, 250). Use .on.mintcream for background."""
    @property
    def mistyrose(self) -> Self:
        """#FFE4E1 · RGB(255, 228, 225). Use .on.mistyrose for background."""
    @property
    def moccasin(self) -> Self:
        """#FFE4B5 · RGB(255, 228, 181). Use .on.moccasin for background."""
    @property
    def navajowhite(self) -> Self:
        """#FFDEAD · RGB(255, 222, 173). Use .on.navajowhite for background."""
    @property
    def navy(self) -> Self:
        """#000080 · RGB(0, 0, 128). Use .on.navy for background."""
    @property
    def oldlace(self) -> Self:
        """#FDF5E6 · RGB(253, 245, 230). Use .on.oldlace for background."""
    @property
    def olive(self) -> Self:
        """#808000 · RGB(128, 128, 0). Use .on.olive for background."""
    @property
    def olivedrab(self) -> Self:
        """#6B8E23 · RGB(107, 142, 35). Use .on.olivedrab for background."""
    @property
    def on(self) -> Self:
        """Apply the next color to the background."""
    @property
    def orange(self) -> Self:
        """#FFA500 · RGB(255, 165, 0). Use .on.orange for background."""
    @property
    def orangered(self) -> Self:
        """#FF4500 · RGB(255, 69, 0). Use .on.orangered for background."""
    @property
    def orchid(self) -> Self:
        """#DA70D6 · RGB(218, 112, 214). Use .on.orchid for background."""
    @property
    def overline(self) -> Self:
        """Overline (ANSI 53)."""
    @property
    def palegoldenrod(self) -> Self:
        """#EEE8AA · RGB(238, 232, 170). Use .on.palegoldenrod for background."""
    @property
    def palegreen(self) -> Self:
        """#98FB98 · RGB(152, 251, 152). Use .on.palegreen for background."""
    @property
    def paleturquoise(self) -> Self:
        """#AFEEEE · RGB(175, 238, 238). Use .on.paleturquoise for background."""
    @property
    def palevioletred(self) -> Self:
        """#DB7093 · RGB(219, 112, 147). Use .on.palevioletred for background."""
    @property
    def papayawhip(self) -> Self:
        """#FFEFD5 · RGB(255, 239, 213). Use .on.papayawhip for background."""
    @property
    def peachpuff(self) -> Self:
        """#FFDAB9 · RGB(255, 218, 185). Use .on.peachpuff for background."""
    @property
    def peru(self) -> Self:
        """#CD853F · RGB(205, 133, 63). Use .on.peru for background."""
    @property
    def pink(self) -> Self:
        """#FFC0CB · RGB(255, 192, 203). Use .on.pink for background."""
    @property
    def plum(self) -> Self:
        """#DDA0DD · RGB(221, 160, 221). Use .on.plum for background."""
    @property
    def powderblue(self) -> Self:
        """#B0E0E6 · RGB(176, 224, 230). Use .on.powderblue for background."""
    @property
    def purple(self) -> Self:
        """#800080 · RGB(128, 0, 128). Use .on.purple for background."""
    @property
    def rapid_blink(self) -> Self:
        """Rapid blink (ANSI 6)."""
    @property
    def rebeccapurple(self) -> Self:
        """#663399 · RGB(102, 51, 153). Use .on.rebeccapurple for background."""
    @property
    def red(self) -> Self:
        """Terminal red. ANSI 31 foreground, 41 background."""
    @property
    def reset(self) -> Self:
        """Reset (ANSI 0)."""
    @property
    def reverse(self) -> Self:
        """Inverse (ANSI 7)."""
    @property
    def rosybrown(self) -> Self:
        """#BC8F8F · RGB(188, 143, 143). Use .on.rosybrown for background."""
    @property
    def royalblue(self) -> Self:
        """#4169E1 · RGB(65, 105, 225). Use .on.royalblue for background."""
    @property
    def saddlebrown(self) -> Self:
        """#8B4513 · RGB(139, 69, 19). Use .on.saddlebrown for background."""
    @property
    def salmon(self) -> Self:
        """#FA8072 · RGB(250, 128, 114). Use .on.salmon for background."""
    @property
    def sandybrown(self) -> Self:
        """#F4A460 · RGB(244, 164, 96). Use .on.sandybrown for background."""
    @property
    def seagreen(self) -> Self:
        """#2E8B57 · RGB(46, 139, 87). Use .on.seagreen for background."""
    @property
    def seashell(self) -> Self:
        """#FFF5EE · RGB(255, 245, 238). Use .on.seashell for background."""
    @property
    def sienna(self) -> Self:
        """#A0522D · RGB(160, 82, 45). Use .on.sienna for background."""
    @property
    def silver(self) -> Self:
        """#C0C0C0 · RGB(192, 192, 192). Use .on.silver for background."""
    @property
    def skyblue(self) -> Self:
        """#87CEEB · RGB(135, 206, 235). Use .on.skyblue for background."""
    @property
    def slateblue(self) -> Self:
        """#6A5ACD · RGB(106, 90, 205). Use .on.slateblue for background."""
    @property
    def slategray(self) -> Self:
        """#708090 · RGB(112, 128, 144). Use .on.slategray for background."""
    @property
    def slategrey(self) -> Self:
        """#708090 · RGB(112, 128, 144). Use .on.slategrey for background."""
    @property
    def slow_blink(self) -> Self:
        """Slow blink (ANSI 5)."""
    @property
    def snow(self) -> Self:
        """#FFFAFA · RGB(255, 250, 250). Use .on.snow for background."""
    @property
    def springgreen(self) -> Self:
        """#00FF7F · RGB(0, 255, 127). Use .on.springgreen for background."""
    @property
    def steelblue(self) -> Self:
        """#4682B4 · RGB(70, 130, 180). Use .on.steelblue for background."""
    @property
    def strike(self) -> Self:
        """Strike (ANSI 9)."""
    @property
    def strikethrough(self) -> Self:
        """Strike (ANSI 9)."""
    @property
    def tan(self) -> Self:
        """#D2B48C · RGB(210, 180, 140). Use .on.tan for background."""
    @property
    def teal(self) -> Self:
        """#008080 · RGB(0, 128, 128). Use .on.teal for background."""
    @property
    def thistle(self) -> Self:
        """#D8BFD8 · RGB(216, 191, 216). Use .on.thistle for background."""
    @property
    def tomato(self) -> Self:
        """#FF6347 · RGB(255, 99, 71). Use .on.tomato for background."""
    @property
    def turquoise(self) -> Self:
        """#40E0D0 · RGB(64, 224, 208). Use .on.turquoise for background."""
    @property
    def underline(self) -> Self:
        """Underline (ANSI 4)."""
    @property
    def violet(self) -> Self:
        """#EE82EE · RGB(238, 130, 238). Use .on.violet for background."""
    @property
    def visible(self) -> Self:
        """Hide the entire string when colors are disabled."""
    @property
    def wheat(self) -> Self:
        """#F5DEB3 · RGB(245, 222, 179). Use .on.wheat for background."""
    @property
    def white(self) -> Self:
        """Terminal white. ANSI 37 foreground, 47 background."""
    @property
    def whitesmoke(self) -> Self:
        """#F5F5F5 · RGB(245, 245, 245). Use .on.whitesmoke for background."""
    @property
    def yellow(self) -> Self:
        """Terminal yellow. ANSI 33 foreground, 43 background."""
    @property
    def yellowgreen(self) -> Self:
        """#9ACD32 · RGB(154, 205, 50). Use .on.yellowgreen for background."""
    # END generated styles

# Only extended styles accept arbitrary theme keys.
class _Theme(StyleBuilder):
    def __getattr__(self, color: str) -> Self: ...
