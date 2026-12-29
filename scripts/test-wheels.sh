#!/usr/bin/env bash
# Run from the repository root with a fresh project environment.
set -euo pipefail

uv sync --frozen --no-install-project
python_path=$(uv run --no-sync python -c "import sys; print(sys.executable)" | tr -d '\r')

check_types() {
    uv run --no-sync pyright --verifytypes coloredstrings
}

# Install by package name so the resolver chooses between matching wheels.
uv pip install --python "$python_path" --no-index --find-links candidates coloredstrings
"$python_path" -c "from coloredstrings import StyleBuilder; assert StyleBuilder.__base__ is object"
check_types
"$python_path" -X dev -m pytest -q

if [[ "${1:-}" != --prebuilt ]]; then
    uvx maturin@1.17.3 build --release --locked -i "$python_path" -o dist
fi
uv pip install --python "$python_path" --reinstall --no-index --find-links candidates --find-links dist coloredstrings
"$python_path" -c "from coloredstrings import StyleBuilder; from coloredstrings._native import StyleBase; assert issubclass(StyleBuilder, StyleBase)"
check_types
"$python_path" -X dev -m pytest -q

export COLOREDSTRINGS_PURE_PYTHON=1
"$python_path" -c "from coloredstrings import StyleBuilder; assert StyleBuilder.__base__ is object"
"$python_path" -X dev -m pytest -q
