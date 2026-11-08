#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
ROOT=${FIFO_PROOF_ROOT:-$(cd -- "$SCRIPT_DIR/../../../.." && pwd)}
OUT=${FIFO_PROOF_OUT:-$(mktemp -d /tmp/ifj-fifo-proof.XXXXXX)}
mkdir -p "$OUT"
export FIFO_PROOF_ROOT="$ROOT" FIFO_PROOF_OUT="$OUT" PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$ROOT"
env -u QMINERS_PYTHON "$ROOT/.venv/bin/python" "$SCRIPT_DIR/test_fifo.py" 2>&1 | tee "$OUT/native.log"
QMINERS_PYTHON=1 "$ROOT/.venv/bin/python" "$SCRIPT_DIR/test_fifo.py" 2>&1 | tee "$OUT/python.log"
cmp "$OUT/native-trace.json" "$OUT/python-trace.json"
printf '%s\n' 'PARITY OK: complete public/private callback traces are byte-identical.'
