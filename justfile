default:
    @just --list

# Format both languages and refresh the palette in the type stubs.
format:
    uv run --frozen python scripts/stubs.py
    uv run --frozen ruff check --fix .
    uv run --frozen ruff format .
    cargo fmt --manifest-path native/Cargo.toml
    cargo fmt --manifest-path native/core/Cargo.toml

# Check the code, public types and tests.
check:
    uv run --frozen python scripts/stubs.py --check
    uv run --frozen ruff check .
    uv run --frozen ruff format --check .
    uv check --frozen
    uv run --frozen pyright tests/typing/check_public_api.py
    uv run --frozen pyright --verifytypes coloredstrings
    cargo fmt --manifest-path native/Cargo.toml --check
    cargo clippy --manifest-path native/Cargo.toml --locked -- -D warnings
    cargo fmt --manifest-path native/core/Cargo.toml --check
    cargo clippy --manifest-path native/core/Cargo.toml --locked --all-targets -- -D warnings
    just test

[positional-arguments]
test *args:
    cargo test --manifest-path native/core/Cargo.toml --locked
    uv run --frozen pytest -q "$@"

hooks:
    uv run --frozen prek install
