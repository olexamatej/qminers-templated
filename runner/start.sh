#!/usr/bin/env bash
# Run under the 16-hour Slurm allocation; all children die with the job.
set -euo pipefail
umask 077
cd /scratch/project/atr-26-7/xwitpe00/qminers-runner
chmod 700 .
export UV_PYTHON_INSTALL_DIR="$PWD/runtime/python"
export UV_PROJECT_ENVIRONMENT="$PWD/runtime/venv"
export QMINERS_NATIVE_CACHE="$PWD/runtime/native-cache"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 QMINERS_FOLD_JOBS=5
unset LD_PRELOAD
mkdir -p data state-round3 runtime/native-cache
runtime/venv/bin/python - <<'PY'
import gzip, hashlib, shutil
from pathlib import Path
identifier = '1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15'
path = Path('data') / (identifier + '.csv')
if not path.exists():
    with gzip.open('repo/data/round3.csv.gz', 'rb') as source, path.open('wb') as output:
        shutil.copyfileobj(source, output)
assert hashlib.file_digest(path.open('rb'), 'sha256').hexdigest() == identifier
secret = Path('secret')
if not secret.exists():
    import secrets
    secret.write_text(secrets.token_hex(32))
secret.chmod(0o600)
PY
(cd repo; ../runtime/venv/bin/python build_native.py) > build.log 2>&1
(cd repo; ../runtime/venv/bin/python -c "from simulator.simulator import ExchangeSimulator; assert ExchangeSimulator.__module__ == 'simulator._engine_native'")
runtime/venv/bin/python repo/runner/service.py --repo repo --state state-round3 --runtime runtime --secret-file secret > service.log 2>&1 &
api_pid=$!
runtime/venv/bin/python repo/runner/dashboard.py --state state-round3 --secret-file secret --upstream 8765 > dashboard.log 2>&1 &
dashboard_pid=$!
trap 'kill "$api_pid" "$dashboard_pid" 2>/dev/null || true' EXIT
wait "$api_pid"
