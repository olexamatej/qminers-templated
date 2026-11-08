#!/usr/bin/env bash
# usage: research/runner_fit_check_20261108/run.sh <name> <auto|fixed>
# auto = what the upload runner does (no --fit -> HB25 per-fold refit); fixed = file coefficients, model available 1350 s.
set -e
N=$1; F=$2; D=research/runner_fit_check_20261108
C=r3-20261108-044500z-runner-fit-check-${N//_/-}
EXTRA=(); [ "$F" = fixed ] && EXTRA=(--fit fixed --model-available-us 1350000000)
QMINERS_FOLD_JOBS=3 uv run python experiment.py run --config experiments/configs/$C.json --folds 5 \
  --initial-train-fraction 0.375 --training-method expanding "${EXTRA[@]}" > $D/out/${N}_$F.json 2> $D/out/${N}_$F.err
.venv/bin/python -I -c "
import json;j=json.load(open('$D/out/${N}_$F.json'));o=j['outcome'];p=[f['metrics']['pnl'] for f in o['folds']]
print('$N $F',j['run'],o['status'],p,round(sum(p),2))"
