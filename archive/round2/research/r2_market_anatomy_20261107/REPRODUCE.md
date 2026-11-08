# Reproduce R2 anatomy

Run from repository root with Python 3.13 and project dependencies. No server, no network, no submission. Preserve original data and use a fresh output directory for each measurement.

```bash
UV_CACHE_DIR=/tmp/r2-anatomy-uv uv run python -c "from simulator.simulator import ExchangeSimulator; assert ExchangeSimulator.__module__ == 'simulator._engine_native'"
# If missing/stale, follow README native build instructions before continuing.

UV_CACHE_DIR=/tmp/r2-anatomy-uv uv run python research/r2_market_anatomy_20261107/analyze.py \
  --data /absolute/path/to/round2.csv --out /tmp/r2-anatomy-new

UV_CACHE_DIR=/tmp/r2-anatomy-uv uv run python research/r2_market_anatomy_20261107/audit_fifo.py \
  --data /absolute/path/to/round2.csv --market /tmp/r2-anatomy-new/market.npy \
  --out /tmp/r2-anatomy-new/independent-fifo.json

UV_CACHE_DIR=/tmp/r2-anatomy-uv uv run python research/r2_market_anatomy_20261107/tails.py \
  --market /tmp/r2-anatomy-new/market.npy --out /tmp/r2-anatomy-new/tails.json

UV_CACHE_DIR=/tmp/r2-anatomy-uv uv run python -m unittest discover \
  -s research/r2_market_anatomy_20261107 -p 'test_*.py' -v

UV_CACHE_DIR=/tmp/r2-anatomy-uv uv run python research/r2_market_anatomy_20261107/verify_results.py
UV_CACHE_DIR=/tmp/r2-anatomy-uv uv run python experiment.py catalog --check
git diff --check
```

Actual run: isolated branch `experiments/r2-20261107-202500z-market-anatomy`, worktree `/tmp/qminers-r2-market-anatomy`; project interpreter `/home/dev/projects/personal/qminers-templated/.venv/bin/python`; `PYTHONPATH=/home/dev/projects/personal/qminers-templated` used the source/native engine from that read-only project. Data read-only from `/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/data/round2.csv`. Native market output SHA-256 `7eb40e6868d569f6a64ca53638256e194dcc00abe59a19cdf6d09f4a9838a665`; 1,313,720 rows × 16 signed int64 columns, documented in summary receipt. Both extraction attempts produced this same market array. The 161 MiB array is reproducible scratch output, not committed; compact metrics, fits, hashes and the rejected attempt are committed.

Source identity: registration `27d3cd23`; initial extractor `bfc0d848`; corrected sampling and primary extraction `c518661b`; independent audit and execution tools `f65f49d8`. Summary receipt records measured source hashes and software versions. This is not a retained formal model or a claim of model correctness from hashes.

`execution.py --out /tmp/execution-new.json` is an offline consumer of the named sibling checkout's immutable fixed-HB5 runner records and F1–F3 ledgers. It asserts compatibility and reconciles accounts before reporting. It does not run strategies or edit sibling state. `fifo_accounting.py` is reused byte-for-byte from that checkout's `research/r2_diagnostic_tools_20261107/analyze.py`, originally by Dominik Huml / gpt-6.1-sol / low, SHA-256 `7be4867164e819efc300906f74133e145201469ab9adb467ac98f07ea55fc5a0`. Test fixtures read only the first 5000 rows of the same R2 source (override its local path with `R2_ANATOMY_DATA`) and the existing repository-relative independent reference at `research/sample_audit_20261107/analyze.py`.

Required evidence survives in results JSON even if sibling scratch logs disappear; re-executing that account audit requires those exact logs. No complete fixed F4/F5 ledgers were supplied. Do not substitute refitted F4/F5 logs.
