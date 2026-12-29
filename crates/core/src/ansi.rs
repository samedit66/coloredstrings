//! Compile opening sequences in application order and close them in reverse.
use crate::color;
use std::fmt::Write;

#[derive(Clone, Copy)]
pub enum Color {
    Standard(u8),
    Indexed(u8),
    Rgb(u8, u8, u8),
}

pub struct Frame {
    pub start: String,
    pub end: String,
    pub reset: bool,
}

impl Frame {
    pub fn new() -> Self {
        Self {
            start: String::with_capacity(24),
            end: String::with_capacity(16),
            reset: false,
        }
    }

    pub fn attribute(&mut self, open: u8, close: u8) {
        if open == 0 {
            self.reset = true;
            return;
        }
        push_sgr(&mut self.start, open);
        self.close(close);
    }

    fn close(&mut self, code: u8) {
        let mut buf = [0; 6];
        self.end.insert_str(0, sgr(code, &mut buf));
    }

    pub fn color(&mut self, value: Color, background: bool, depth: u8) {
        let offset = if background { 10 } else { 0 };
        let prefix = 38 + offset;
        match value {
            Color::Standard(code) => push_sgr(&mut self.start, code.saturating_add(offset)),
            Color::Rgb(r, g, b) if depth == 3 => {
                write!(self.start, "\x1b[{prefix};2;{r};{g};{b}m").unwrap()
            }
            other => {
                let index = match other {
                    Color::Indexed(index) => index,
                    Color::Rgb(r, g, b) => color::palette(r, g, b),
                    Color::Standard(_) => unreachable!(),
                };
                if depth == 1 {
                    push_sgr(
                        &mut self.start,
                        color::ansi16(index.into(), 1e-9) as u8 + offset,
                    );
                } else {
                    write!(self.start, "\x1b[{prefix};5;{index}m").unwrap();
                }
            }
        }
        self.close(39 + offset);
    }
}
impl Default for Frame {
    fn default() -> Self {
        Self::new()
    }
}

pub fn push_sgr(out: &mut String, n: u8) {
    out.push_str(sgr(n, &mut [0; 6]));
}

fn sgr(n: u8, buf: &mut [u8; 6]) -> &str {
    let digits = if n >= 100 {
        3
    } else if n >= 10 {
        2
    } else {
        1
    };
    buf[0] = 27;
    buf[1] = b'[';
    if digits == 3 {
        buf[2] = b'0' + n / 100;
    }
    if digits >= 2 {
        buf[digits] = b'0' + (n / 10) % 10;
    }
    buf[digits + 1] = b'0' + n % 10;
    buf[digits + 2] = b'm';
    std::str::from_utf8(&buf[..digits + 3]).unwrap()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn reversed_closes_preserve_shared_resets() {
        let mut frame = Frame::new();
        frame.attribute(0, 0);
        frame.color(Color::Standard(94), true, 1);
        frame.attribute(1, 22);
        frame.attribute(2, 22);
        assert!(frame.reset);
        assert_eq!(frame.start, "\x1b[104m\x1b[1m\x1b[2m");
        assert_eq!(frame.end, "\x1b[22m\x1b[22m\x1b[49m");
    }

    #[test]
    fn color_depth_controls_output() {
        for (depth, expected) in [
            (1, "\x1b[30m\x1b[101m"),
            (2, "\x1b[38;5;23m\x1b[48;5;196m"),
            (3, "\x1b[38;2;20;40;60m\x1b[48;5;196m"),
        ] {
            let mut frame = Frame::new();
            frame.color(Color::Rgb(20, 40, 60), false, depth);
            frame.color(Color::Indexed(196), true, depth);
            assert_eq!(frame.start, expected);
            assert_eq!(frame.end, "\x1b[49m\x1b[39m");
        }
    }
}
