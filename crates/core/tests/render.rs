use coloredstrings_core::{multiline_bytes, nested::Rules, palette, strip::strip};

#[test]
fn shared_closing_codes_reopen_in_reverse_order() {
    let rules =
        Rules::compile([("\x1b[1m", "\x1b[22m"), ("\x1b[2m", "\x1b[22m")].into_iter()).unwrap();
    assert_eq!(
        rules.render("x\x1b[22my", "<", "+", ">"),
        "<x\x1b[22m\x1b[2m\x1b[1my>"
    );
}

#[test]
fn reset_is_only_applied_to_the_first_line() {
    let rules = Rules::compile(std::iter::empty()).unwrap();
    for n in 0..16 {
        let pad = ".".repeat(n);
        let text = format!("{pad}я🌈\x1b[0mx\r\n\n\x1b[");
        assert_eq!(
            rules.render(&text, "!<", "<", ">"),
            format!("!<{pad}я🌈\x1b[0m<x>\r\n<>\n<\x1b[>")
        );
    }
}

#[test]
fn links_require_ordered_replacement() {
    assert!(Rules::compile([("open", "\x1b]8;;\x1b\\")].into_iter()).is_none());
}

#[test]
fn unicode_bytes_survive_line_boundaries() {
    assert_eq!(
        multiline_bytes(b"\xed\xa0\x80\r\n\xed\xbf\xbf\n", b"!<", b"<", b">"),
        b"!<\xed\xa0\x80>\r\n<\xed\xbf\xbf>\n<>"
    );
}

#[test]
fn strip_preserves_malformed_sequences_and_payloads() {
    assert_eq!(strip(b"\x1b]incomplete"), None);
    assert_eq!(strip(b"\x1b["), None);
    assert_eq!(
        strip(b"a\x1b[31mb\x1b[0m\x1b]8;;url\x07c\x1b]8;;\x1b\\\x1b[").unwrap(),
        b"abc\x1b["
    );
    assert_eq!(
        strip(b"\xc2\x9b31m\xed\xa0\x80\xc2\x9dtitle\xc2\x9c").unwrap(),
        b"\xed\xa0\x80"
    );
}

#[test]
fn palette_matches_the_source() {
    let colors = palette::named_colors();
    assert_eq!(
        colors.len(),
        include_str!("../colors.csv").lines().count() - 1
    );
    assert_eq!(palette::parse(" ReBeccAPurple "), Some((102, 51, 153)));
    assert_eq!(palette::parse("#639"), palette::parse("rebeccapurple"));
    assert_eq!(palette::parse("green"), Some((0, 128, 0)));
    assert_eq!(palette::parse("invalid"), None);
}
