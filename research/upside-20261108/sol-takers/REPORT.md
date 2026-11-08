# Wider-spread ordinary taker research

Selected: **frozen baseline**. No submission, deployment, repository edits, or Git changes.

Frozen baseline: PnL **1,309,303.69**, inventory penalty **13,699.31**, sampled1s maximum drawdown **3,144**. The two supplied baseline result/curve pairs are byte-identical (`control-reuse.json`).

| Variant | PnL | Delta | paired60s t | Penalty | sampled1s DD | Temporal fifth deltas |
|---|---:|---:|---:|---:|---:|---|
| w2_budget | 1,309,162.69 | -141.00 | -1.000 | 13,699.31 | 3,144 | +0.00, -141.00, +0.00, +0.00, +0.00 |
| w2_volatile | 1,309,180.22 | -123.47 | -0.091 | 13,593.78 | 3,144 | +341.00, -264.00, -495.00, +472.53, -178.00 |
| w2_opf | 1,308,991.69 | -312.00 | -0.353 | 13,699.31 | 3,344 | -400.00, +166.00, -288.00, +214.00, -4.00 |
| w2_persist | 1,307,369.69 | -1,934.00 | -1.047 | 13,699.31 | 3,144 | -225.00, -620.00, -1070.00, +320.00, -339.00 |
| w2_reduce | 1,307,686.69 | -1,617.00 | -0.964 | 13,699.31 | 3,144 | -682.00, -129.00, -989.00, +261.00, -78.00 |
| w23_consensus | 1,304,311.69 | -4,992.00 | -2.450 | 13,699.31 | 3,144 | -879.00, -1418.00, -1602.00, -365.00, -728.00 |

Each paired statistic uses100 successive60s PnL-difference increments (last block includes terminal liquidation). Fifth boundaries are elapsed0/1200/2400/3600/4800/final; they are descriptive, not evaluation splits. Curves contain6001 points through elapsed5999.993427s, representing every2,398,520-event continuous replay. All sources stayed unchanged during replay.

## Interpretation

Hypothetical touch-entry markouts did not translate into a measured executable improvement under these cost/confidence rules. A possible explanation is that ordinary wide takes add or displace trades in a policy already carrying forecast-aligned inventory and quoting inside wider spreads; that attribution is not established by these aggregate receipts. The tested mechanisms are calm entry, volatile-regime entry, direct OPF, short persistent signals, inventory-only recycling, and OPF/FV consensus at spreads2/3.

No positive paired-t>=2 mechanism found; no threshold/size neighborhood expanded. Frozen baseline existing five-point local region is reused as prior evidence, not newly rerun.

## Verification

The scratch checks exercise actual callbacks/order requests: spread/cost/agreement gates, cooldown/settle gates, unchanged spread1 behavior, pending-IOC duplication, band-based sizing, continuous confirmation/reset, and reduce-only non-reversal. AST checks preserve every existing method except the narrow callback insertion and optional IOC size argument; the rider is identical. Four project CLI tests verify full-file continuity/weights, logs parity, overwrite refusal and empty-tape rejection. Tests are scratch-only, outside CI.

Commands (from `/tmp/qminers-clean-round4`):

```bash
.venv/bin/python /tmp/r4-upside-sol-takers-20261108/verify.py
.venv/bin/python evaluate.py /tmp/r4-upside-sol-takers-20261108/best.py data/round4_public.csv --output /tmp/r4-upside-sol-takers-20261108/reproduce-best-NEW
```

The reproduction output must be a new directory. Exact commands for all six attempts are in their JSON receipts; raw evaluator stdout and complete curve/result paths are retained. `attempts.jsonl` includes hypothesis before run, all parameters, source/data hashes, attribution, runtime, metrics, block differences, fifths and artifacts.

Attribution: research sub-agent / sol-takers; model `gpt-6.1-sol`; reasoning effort `high`. All replays use5ms latency, free±100, hard1000, penalty10,000/s, unchanged Python simulator; maximum one replay concurrently in this lane.

Every Round4 public row is TRAIN; these measured comparisons do not establish independent generalization.

## Predeclared hypotheses and receipts

- **w2_budget**: Spread2 blended forecasts above1.2 with OPF agreement and two ticks residual edge budget improve executable PnL while capping individual takes at100 and preserving rider. Source SHA256 `ffeee6ef9bc5da3c0a3090969885282e6a648f403191f04bc416843d72db67f0`. Receipt `w2_budget.json`; source `w2_budget.py`; curve `/tmp/r4-upside-sol-takers-20261108/w2_budget-run/pnl.csv`.
- **w2_volatile**: Calm-only spread2 opportunities were negligible (-141 PnL); allow wide cost-budgeted OPF-confirmed takes in volatility-gated state, retaining the70ms settle rule and100lot band sizing. Source SHA256 `190f8698324b71364cd6db6be6adfee10cb2256221d79a66723d2548a4bd5441`. Receipt `w2_volatile.json`; source `w2_volatile.py`; curve `/tmp/r4-upside-sol-takers-20261108/w2_volatile-run/pnl.csv`.
- **w2_opf**: Direct spread2-specific OPF in tick units may select executable wider-spread moves missed by the compressed blend; require forecast>3.76ticks, preserve70ms settle and100lot cap. Source SHA256 `83ff9462917378f83452367da24afd4c31f2d35ddfad5cc69a4c35325681be26`. Receipt `w2_opf.json`; source `w2_opf.py`; curve `/tmp/r4-upside-sol-takers-20261108/w2_opf-run/pnl.csv`.
- **w2_persist**: Permit fresh spread2 moves only after10ms uninterrupted cost-qualified OPF-agreeing signal, replacing70ms post-mid exclusion; preserve100lot cap and all narrow behavior. Source SHA256 `402cdde73d077260221483f0667ea7d16e176aa4c8c65539e683b8cb844847ab`. Receipt `w2_persist.json`; source `w2_persist.py`; curve `/tmp/r4-upside-sol-takers-20261108/w2_persist-run/pnl.csv`.
- **w2_reduce**: Use spread2 takes only to recycle opposing inventory to flat, with OPF confirmation and lower explicit cost budget; no reversal or additional absolute exposure is allowed. Source SHA256 `974d5ef44944bce2b23dfb16a01b52b287428101c9315b7764bed886929e299e`. Receipt `w2_reduce.json`; source `w2_reduce.py`; curve `/tmp/r4-upside-sol-takers-20261108/w2_reduce-run/pnl.csv`.
- **w23_consensus**: Allow spread2/3 only with OPF plus FV directional consensus and10ms uninterrupted cost-qualified signal, paying spread-dependent budget and keeping100lot cap. Source SHA256 `691ee6a271090ad62e6706ec36bdd2d03233bcd98974e5697031dfba6f38953e`. Receipt `w23_consensus.json`; source `w23_consensus.py`; curve `/tmp/r4-upside-sol-takers-20261108/w23_consensus-run/pnl.csv`.
