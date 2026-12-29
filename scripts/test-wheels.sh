#!/usr/bin/env bash
# Run from the repository root with a fresh project environment.
set -euo pipefail

uv sync --frozen --no-install-project
python_path=$(uv run --no-sync python -c "import sys; print(sys.executable)" | tr -d '\r')

if [[ "${1:-}" != --prebuilt ]]; then
    uvx maturin@1.17.3 build --release --locked -i "$python_path" -o dist
fi
uv pip install --python "$python_path" --reinstall --no-index --find-links dist coloredstrings
"$python_path" -c "from coloredstrings import StyleBuilder; from coloredstrings._native import StyleBase; assert issubclass(StyleBuilder, StyleBase)"
uv run --no-sync pyright --verifytypes coloredstrings
"$python_path" -X dev -m pytest -q
