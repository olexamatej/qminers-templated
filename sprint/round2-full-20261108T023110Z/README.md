# C003 and C006 — full Round 2 historical replay

User request: run c003 and c006 against round2 full tape.

Protocol fixed before measurement: unchanged active strategy defaults, existing embedded R3 fits, no fitting or tuning; two independent continuous accounts across all 2,193,064 Round 2 events. Native engine; public depth 20 ticks, 5 ms latency, soft inventory band ±100, hard potential-position limit 1000, breach penalty 10,000/second. Compare net PnL and penalty. This is an exposed historical cross-round replay, not a new development benchmark or untouched holdout. Both runs completed successfully and processed the complete tape.

Attribution: {"member": "LufyCZ", "model": "gpt-6.1-sol", "reasoning_effort": "high"}

## Results

| Model | Net PnL | Breach penalty | Filled orders | Traded volume | End inventory | Runtime |
|---|---:|---:|---:|---:|---:|---:|
| [C003](c003/result.json) | 419,907.52 | 1,093.48 | 8,828 | 1,047,990 | 100 | 68.77 s |
| [C006](c006/result.json) | 425,751.72 | 763.28 | 8,815 | 1,044,218 | 100 | 137.12 s |

C006 minus C003: **+5,844.20 net PnL (+1.39%)**, with 330.20 less penalty. This single historical tape does not establish significance; `pnl_se` is about 26.4k for each strategy. No promotion decision follows from this replay.

Each model directory retains the exact measured `strategy.py`, `command.txt`, `provenance.json` (source/data/engine/lock hashes, Git state, attribution), `outcome.json`, original `result.json`/`metadata.json`, sampled `pnl.csv`, and stdout/stderr. The final progress record confirms all events were processed.
