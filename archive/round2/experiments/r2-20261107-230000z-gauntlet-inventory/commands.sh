#!/usr/bin/env bash
# Evidence recipe. Running this creates NEW immutable market runs.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
PY=/home/dev/projects/personal/qminers-templated/.venv/bin/python
ID=r2-20261107-230000z-gauntlet-inventory
"$PY" experiment.py cache --dataset 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4 --file /tmp/qminers-shared-experiment-cache/data/round2.csv.gz
# Original uv build failed DNS; supplied interpreter build succeeded without installs.
"$PY" build_native.py
"$PY" -c "from simulator.simulator import ExchangeSimulator; assert ExchangeSimulator.__module__ == 'simulator._engine_native'"
"$PY" experiment.py doctor --dataset 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4
PYTHONPATH=. "$PY" "experiments/$ID/verify.py"
for candidate in baseline reserve sparse; do
  "$PY" experiment.py run --config "experiments/configs/$ID-$candidate.json" --fit fixed --model-available-us 1350000000 --folds 5 --initial-train-fraction .375 --member 'Dominik Huml' --model gpt-6-astra --effort high
done
