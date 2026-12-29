//! Allocation-aware ANSI output for UTF-8 strings.
pub mod ansi;
pub mod color;
pub mod nested;
pub mod palette;
pub mod strip;

#[derive(Clone, Copy)]
pub struct Style<'a> {
    prefix: &'a str,
    suffix: &'a str,
}

impl<'a> Style<'a> {
    pub const RED: Self = Self::new("\x1b[31m", "\x1b[39m");
    pub const BOLD_RED: Self = Self::new("\x1b[31m\x1b[1m", "\x1b[22m\x1b[39m");
    pub const fn new(prefix: &'a str, suffix: &'a str) -> Self {
        Self { prefix, suffix }
    }

    #[inline]
    fn output_len(self, text: &str) -> usize {
        (self.prefix.len() + text.len())
            .checked_add(self.suffix.len())
            .expect("capacity overflow")
    }

    /// Wrap a single plain line. Embedded control codes are passed through.
    #[inline]
    pub fn paint(self, text: &str) -> String {
        let mut out = String::with_capacity(self.output_len(text));
        self.write_to(&mut out, text);
        out
    }

    #[inline]
    pub fn write_to(self, out: &mut String, text: &str) {
        let n = self.output_len(text);
        out.reserve(n);
        // SAFETY: all three inputs are valid UTF-8 disjoint from the
        // reserved destination. Publish the length only after all copies.
        unsafe {
            let buf = out.as_mut_vec();
            let start = buf.len();
            let dst = buf.as_mut_ptr().add(start);
            let body = dst.add(self.prefix.len());
            std::ptr::copy_nonoverlapping(self.prefix.as_ptr(), dst, self.prefix.len());
            std::ptr::copy_nonoverlapping(
                self.suffix.as_ptr(),
                body.add(text.len()),
                self.suffix.len(),
            );
            // Overlapping endpoints cover the body without a variable-size memcpy.
            let len = text.len();
            if (16..=32).contains(&len) {
                std::ptr::copy_nonoverlapping(text.as_ptr(), body, 16);
                std::ptr::copy_nonoverlapping(text.as_ptr().add(len - 16), body.add(len - 16), 16);
            } else {
                std::ptr::copy_nonoverlapping(text.as_ptr(), body, len);
            }
            buf.set_len(start + n);
        }
    }

    /// Close styles before LF or CRLF and reopen them on the next line.
    /// A leading reset belongs only on the first line.
    pub fn multiline(self, text: &str, reopen: &str) -> String {
        let out = multiline_bytes(
            text.as_bytes(),
            self.prefix.as_bytes(),
            reopen.as_bytes(),
            self.suffix.as_bytes(),
        );
        String::from_utf8(out).expect("line boundaries preserve UTF-8")
    }
}

/// Also accepts surrogate-preserving UTF-8 from Python. Only split on ASCII.
pub fn multiline_bytes(text: &[u8], prefix: &[u8], reopen: &[u8], end: &[u8]) -> Vec<u8> {
    let mut out = Vec::with_capacity(prefix.len() + text.len() + end.len() + text.len().min(4096));
    out.extend_from_slice(prefix);
    for line in text.split_inclusive(|&c| c == b'\n') {
        if let Some(body) = line.strip_suffix(b"\n") {
            let body = body.strip_suffix(b"\r").unwrap_or(body);
            out.extend_from_slice(body);
            out.extend_from_slice(end);
            out.extend_from_slice(&line[body.len()..]);
            out.extend_from_slice(reopen);
        } else {
            out.extend_from_slice(line);
        }
    }
    out.extend_from_slice(end);
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn owned_and_appended_lines_match() {
        for s in ["", "abc", "🌈", "é\0Я"] {
            let expected = format!("\x1b[31m\x1b[1m{s}\x1b[22m\x1b[39m");
            let mut out = String::from("log ");
            Style::BOLD_RED.write_to(&mut out, s);
            assert_eq!(out, format!("log {expected}"));
            assert_eq!(Style::BOLD_RED.paint(s), expected);
        }
    }

    #[test]
    fn short_copies_preserve_utf8_and_existing_output() {
        let style = Style::new("🌈", "é");
        for len in 12..=36 {
            // The 16-byte boundaries can fall inside a code point.
            let text = format!("{}🙂é🙂", "x".repeat(len - 10));
            let expected = format!("🌈{text}é");
            assert_eq!(style.paint(&text), expected);
            let mut out = String::from("log ");
            style.write_to(&mut out, &text);
            assert_eq!(out, format!("log {expected}"));
        }
    }

    #[test]
    fn append_across_reallocations() {
        let style = Style::new("🌈", "é");
        let mut out = String::new();
        let mut expected = String::new();
        for n in [0, 1, 32, 1024, 4096] {
            let text = "a\0Я".repeat(n);
            style.write_to(&mut out, &text);
            expected.push_str(&format!("🌈{text}é"));
            assert_eq!(out, expected);
        }
    }

    #[test]
    fn preserve_line_endings() {
        assert_eq!(
            Style::new("!<", ">").multiline("x\r\ny\nz", "<"),
            "!<x>\r\n<y>\n<z>"
        );
    }

    #[test]
    fn palette_bounds_and_shorthand() {
        assert_eq!(color::hex_rgb("0x#fc0"), Some((255, 204, 0)));
        assert_eq!(color::hex_rgb("ff??ff"), None);
        assert_eq!(color::palette(0, 0, 0), 16);
        assert_eq!(color::palette(255, 255, 255), 231);
        assert_eq!(color::ansi16(196, 1e-9), 91);
    }
}
