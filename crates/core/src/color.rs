pub fn palette(r: u8, g: u8, b: u8) -> u8 {
    if r.abs_diff(g) <= 1 && r.abs_diff(b) <= 1 {
        return match r {
            0..=7 => 16,
            249..=255 => 231,
            _ => 232 + ((u16::from(r - 8) * 24 + 123) / 247) as u8,
        };
    }
    let level = |v: u8| ((u16::from(v) + 25) / 51) as u8;
    16 + 36 * level(r) + 6 * level(g) + level(b)
}

pub fn ansi16(code: i64, eps: f64) -> i64 {
    if code < 8 {
        return 30 + code;
    }
    if code < 16 {
        return 90 + code - 8;
    }
    let (r, g, b) = if code >= 232 {
        let v = ((code - 232) as f64 * 10.0 + 8.0) / 255.0;
        (v, v, v)
    } else {
        let n = code - 16;
        (
            (n / 36) as f64 / 5.0,
            ((n % 36) / 6) as f64 / 5.0,
            (n % 6) as f64 / 5.0,
        )
    };
    let value = r.max(g).max(b) * 2.0;
    if value < eps {
        return 30;
    }
    let bits = r.round() as i64 | ((g.round() as i64) << 1) | ((b.round() as i64) << 2);
    30 + bits + if (value - 2.0).abs() < eps { 60 } else { 0 }
}

pub fn hex_rgb(text: &str) -> Option<(u8, u8, u8)> {
    let text = text.strip_prefix("0x").unwrap_or(text);
    let digits = text.strip_prefix('#').unwrap_or(text);
    if !matches!(digits.len(), 3 | 6) || !digits.bytes().all(|c| c.is_ascii_hexdigit()) {
        return None;
    }
    let n = u32::from_str_radix(digits, 16).ok()?;
    Some(if digits.len() == 3 {
        (
            ((n >> 8) * 17) as u8,
            (((n >> 4) & 15) * 17) as u8,
            ((n & 15) * 17) as u8,
        )
    } else {
        ((n >> 16) as u8, (n >> 8) as u8, n as u8)
    })
}
