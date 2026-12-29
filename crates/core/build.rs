use std::{env, fmt::Write, fs, path::PathBuf};

fn main() {
    println!("cargo:rerun-if-changed=colors.csv");
    let mut code = String::from("Palette::from([");
    for row in include_str!("colors.csv").lines().skip(1) {
        let (name, channels) = row.split_once(',').expect("CSS color name and RGB");
        let rgb: Vec<u8> = channels
            .split(',')
            .map(|v| v.parse().expect("RGB byte"))
            .collect();
        let [r, g, b] = rgb[..] else {
            panic!("expected three components for {name}")
        };
        writeln!(code, "({name:?}, ({r},{g},{b})),").unwrap();
    }
    code.push_str("])");
    fs::write(
        PathBuf::from(env::var_os("OUT_DIR").unwrap()).join("colors.rs"),
        code,
    )
    .unwrap();
}
