//! Plain UTF-8 lines. Measure owned output and reuse of a caller's String separately.
use colored::Colorize;
use coloredstrings_core::Style;
use owo_colors::OwoColorize;
use std::{fmt::Write, hint::black_box, time::Instant};

fn measure(mut f: impl FnMut(), n: usize) -> f64 {
    let start = Instant::now();
    for _ in 0..n {
        f();
    }
    start.elapsed().as_secs_f64() * 1e9 / n as f64
}

fn run(
    round: usize,
    name: &str,
    text: &str,
    mut own: impl FnMut(&str) -> String,
    mut reuse: impl FnMut(&str, &mut String),
) {
    let mut buffer = String::with_capacity(text.len() + 32);
    let sample = own(text);
    reuse(text, &mut buffer);
    assert_eq!(sample, buffer);
    let (open, close) = sample.split_once(text).unwrap();
    assert!(open.starts_with("\x1b[") && open.contains("31") && close.starts_with("\x1b["));
    let n = if text.len() > 1000 { 30000 } else { 100000 };
    let a = measure(
        || {
            drop(black_box(own(black_box(text))));
        },
        n,
    );
    let b = measure(
        || {
            buffer.clear();
            reuse(black_box(text), &mut buffer);
            black_box(&buffer);
        },
        n,
    );
    if round > 0 {
        println!("{},{name},{round},{a:.3},{b:.3}", text.len());
    }
}
fn main() {
    colored::control::set_override(true);
    println!("bytes,library,round,owned_ns,reused_ns");
    let red = anstyle::AnsiColor::Red.on_default();
    let prefix = red.to_string();
    let reset = format!("{red:#}");
    for n in [32, 1024, 4096] {
        let text = "x".repeat(n);
        // Rotate the starting library so all contenders see the same warmup.
        for round in 0..12 {
            for step in 0..6 {
                match (round + step) % 6 {
                    0 => run(
                        round,
                        "coloredstrings",
                        &text,
                        |s| Style::RED.paint(s),
                        |s, b| Style::RED.write_to(b, s),
                    ),
                    1 => run(
                        round,
                        "anstyle-cached",
                        &text,
                        |s| [prefix.as_str(), s, reset.as_str()].concat(),
                        |s, b| {
                            b.push_str(&prefix);
                            b.push_str(s);
                            b.push_str(&reset);
                        },
                    ),
                    2 => run(
                        round,
                        "owo-colors",
                        &text,
                        |s| OwoColorize::red(&s).to_string(),
                        |s, b| write!(b, "{}", OwoColorize::red(&s)).unwrap(),
                    ),
                    3 => run(
                        round,
                        "nu-ansi-term",
                        &text,
                        |s| nu_ansi_term::Color::Red.paint(s).to_string(),
                        |s, b| write!(b, "{}", nu_ansi_term::Color::Red.paint(s)).unwrap(),
                    ),
                    4 => run(
                        round,
                        "colored",
                        &text,
                        |s| Colorize::red(s).to_string(),
                        |s, b| write!(b, "{}", Colorize::red(s)).unwrap(),
                    ),
                    5 => run(
                        round,
                        "anstyle",
                        &text,
                        |s| format!("{red}{s}{red:#}"),
                        |s, b| write!(b, "{red}{s}{red:#}").unwrap(),
                    ),
                    _ => unreachable!(),
                }
            }
        }
    }
}
