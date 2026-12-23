#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
cmake -S engine -B build
cmake --build build -j2
ctest --test-dir build --output-on-failure
python3 -m unittest discover -s simulator -v
(cd backend && ../.venv/bin/python -m unittest -v)
(cd frontend && npm run build)
