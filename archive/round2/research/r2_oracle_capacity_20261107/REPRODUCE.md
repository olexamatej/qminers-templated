# Reproduction

Use a fresh output path for each run. No server or network is needed. All economic source access is restricted to the produced train prefix.

```bash
python3 research/r2_oracle_capacity_20261107/prepare_prefix.py \
  --source /absolute/path/to/round2.csv --out /tmp/oracle-train-new.csv \
  --receipt /tmp/oracle-prefix-new.json

UV_CACHE_DIR=/tmp/r2-anatomy-uv uv run python -c "from simulator.simulator import ExchangeSimulator; assert ExchangeSimulator.__module__ == 'simulator._engine_native'"

UV_CACHE_DIR=/tmp/r2-anatomy-uv uv run python max_gain.py /tmp/oracle-train-new.csv \
  --iterations 2 --band 100 --output /tmp/oracle-maker-taker-new.json
UV_CACHE_DIR=/tmp/r2-anatomy-uv uv run python hindsight_pnl.py /tmp/oracle-train-new.csv \
  --horizon-ms 1000 --position 100 --output /tmp/oracle-ioc-new.json
UV_CACHE_DIR=/tmp/r2-anatomy-uv uv run python research/r2_oracle_capacity_20261107/baseline.py \
  --project-root "$PWD" --data /tmp/oracle-train-new.csv --out /tmp/oracle-hb5-new.json
UV_CACHE_DIR=/tmp/r2-anatomy-uv uv run python pnl_upper_bound.py /tmp/oracle-train-new.csv \
  --output /tmp/oracle-flat-upper-new.json

# Expected fail-closed for this prefix: terminal proof does not cover final G sell.
UV_CACHE_DIR=/tmp/r2-anatomy-uv uv run python maximum_pnl.py /tmp/oracle-train-new.csv \
  --strategy strategies/hybrid_mm_hb5.py --bucket-seconds 10 --solver-seconds 30 \
  --output /tmp/oracle-general-certificate-new.json

UV_CACHE_DIR=/tmp/r2-anatomy-uv uv run python research/r2_oracle_capacity_20261107/verify.py
```

Actual source project/interpreter was `/home/dev/projects/personal/qminers-templated` and its `.venv/bin/python`; CLI scripts were invoked by absolute path from isolated worktree `/tmp/qminers-r2-oracle-capacity`. This gives those CLIs the source project's native engine. The explicit baseline driver inserts that project before importing, then asserts native backend. Source identities are included in each measured JSON and checked by verify.py.

Tests used `uv run python -m unittest discover -s tests -p '<test name>' -v`, separately for `test_max_gain.py`, `test_maximum_pnl.py`, `test_hindsight_pnl.py`. Logs are retained under results. No oracle source or simulator implementation was edited. Model attribution and every attempted result are retained in the registered report and results.
