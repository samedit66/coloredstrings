default:
    @just --list

# Format both languages and refresh the palette in the type stubs.
format:
    uv run --frozen python scripts/stubs.py
    uv run --frozen ruff check --fix .
    uv run --frozen ruff format .
    cargo fmt --all

# Check the code, public types and tests.
check:
    uv run --frozen python scripts/stubs.py --check
    uv run --frozen ruff check .
    uv run --frozen ruff format --check .
    uv check --frozen
    uv run --frozen pyright tests/typing/check_public_api.py
    uv run --frozen pyright --verifytypes coloredstrings
    uv run --frozen python benchmarks/render.py --check
    cargo fmt --all --check
    cargo clippy --workspace --locked --all-targets -- -D warnings
    just test

[positional-arguments]
test *args:
    cargo test --workspace --locked
    uv run --frozen pytest -q "$@"

# Measure Python and Rust release builds without changing published results.
bench:
    uv sync --frozen --reinstall-package coloredstrings
    uv run --no-sync python benchmarks/wrapper.py
    uv run --no-sync --with-requirements benchmarks/requirements.txt python benchmarks/run.py

hooks:
    uv run --frozen prek install
