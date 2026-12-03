#!/usr/bin/env bash
# Stack-specific: replace with your project's linter.
set -euo pipefail
cd "$(dirname "$0")/.."
PY=$(command -v python || command -v python3)
"$PY" -m compileall -q app tests
