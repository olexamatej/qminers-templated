#!/usr/bin/env bash
set -euo pipefail
ROOT=/home/dev/.t3/worktrees/qminers-templated/research-r2-jump-risk
OUT=/tmp/ifj-fifo-proof
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$ROOT"
env -u QMINERS_PYTHON "$ROOT/.venv/bin/python" "$OUT/test_fifo.py" 2>&1 | tee "$OUT/native.log"
QMINERS_PYTHON=1 "$ROOT/.venv/bin/python" "$OUT/test_fifo.py" 2>&1 | tee "$OUT/python.log"
cmp "$OUT/native-trace.json" "$OUT/python-trace.json"
printf '%s\n' 'PARITY OK: complete public/private callback traces are byte-identical.'
