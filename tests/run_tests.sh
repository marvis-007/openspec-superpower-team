#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
if command -v python3 >/dev/null 2>&1 && python3 --version >/dev/null 2>&1; then
  PYTHON_BIN="python3"
elif command -v python >/dev/null 2>&1 && python --version >/dev/null 2>&1; then
  PYTHON_BIN="python"
else
  echo "Error: Python 3 is required." >&2
  exit 1
fi

echo ">>> 1/2 Running repository structure & guardrail validator..."
"$PYTHON_BIN" "$REPO_ROOT/tests/validate_repo.py"

echo ""
echo ">>> 2/2 Running end-to-end installer no-clobber tests..."
"$PYTHON_BIN" "$REPO_ROOT/tests/test_installers.py"
