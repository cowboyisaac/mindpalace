#!/bin/sh
# One command for the whole safety net: structure, quotes, and every test. No model calls.
cd "$(dirname "$0")/.." || exit 1
python3 -I tools/gems.py check | tail -1 || exit 1
for t in tests/test_*.py; do
  printf '%s: ' "$t"
  python3 -I "$t" 2>&1 | grep -E '^(OK|FAILED)' || exit 1
done
