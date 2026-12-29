// CSS named colors from https://drafts.csswg.org/css-color/#named-colors
pub type Palette = std::collections::BTreeMap<&'static str, (u8, u8, u8)>;
static COLORS: std::sync::LazyLock<Palette> =
    std::sync::LazyLock::new(|| include!(concat!(env!("OUT_DIR"), "/colors.rs")));

pub fn named_colors() -> Palette {
    COLORS.clone()
}

pub fn parse(name: &str) -> Option<(u8, u8, u8)> {
    let name = name.trim();
    let lower;
    let key = if name.bytes().any(|c| c.is_ascii_uppercase()) {
        lower = name.to_ascii_lowercase();
        &lower
    } else {
        name
    };
    COLORS
        .get(key)
        .copied()
        .or_else(|| crate::color::hex_rgb(key))
}
