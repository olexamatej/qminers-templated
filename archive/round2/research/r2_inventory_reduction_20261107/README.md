# R2 inventory reduction: preregistration

Member: configured Git identity; model gpt-6.1-sol; effort low.

Hypothesis (before measurement): lowering HB5 spread-1 inventory-reducing passive quote edge from 0.1 to 0.0 increases traded volume and net PnL. Only EDGE_RED changes; EDGE2_RED, forecast, takes, ENTRY and risk unchanged. Queue-MM fair remains mid + QI_SCALE*(0.096*qi+0.296*qi³) at spread 1; forecast FAIR_K contribution remains. Prices round through floor/ceil; change can promote a reduction quote by one tick, never crosses the spread.

Baseline: 20261107T193230405380Z-56e89ae94031, frozen HB5 f2747b98c75305e9d73efcecb9fdb62bce862259ee73be3e5bfa43cc7609bd58. Five expanding folds, init .375, fixed historical weights available at 67 us; R2 train [67,3600000000). Success: greater summed PnL and volume, no greater penalty, no worse worst fold. No turnover inferred from filled order IDs. Full turnover mechanism needs fill logs.

Verification L0: exact one-constant source diff, frozen runner/engine source match, native backend assert, run receipts and actual volume/penalty/fold metrics. Central registration/catalog owned by lead, notified before measurement.

Results: not run.

## Measured results and decision

Read the completed central receipt; no duplicate replay was started. Exact one-line source diff and all non-strategy source hashes, evaluation spec/folds/fit, dataset metadata, execution configuration and native backend matched. Candidate snapshot equals our predeclared strategy byte-for-byte.

| Metric | HB5 fixed | EDGE_RED=0 | Delta |
|---|---:|---:|---:|
| Net PnL | 14498.87 | 14718.87 | +220.00 (+1.52%) |
| Traded lots | 464402 | 485853 | +21451 (+4.62%) |
| Penalty | 545.13 | 545.13 | 0 |
| Filled order IDs | 4654 | 4949 | +295 |

Candidate fold PnL: [16820, -27774, -8959.13, 13390, 21242]. Paired deltas: [+613, -682, +1159, +308, -1178]; 3/5 wins. Every fold has higher actual traded volume. Net PnL/lot falls from 0.0312205 to 0.0302949.

**ODLOŽIT promotion:** worst fold deteriorates by 682, failing the preregistered criterion. **POKRAČOVAT** only with existing matched fill-log diagnostics if needed to explain the volume increase; no threshold sweep justified. **NEJISTÉ:** shorter inventory holding time, directional turnover and reduction fill markouts were not measured in this no-log WF receipt; fills do not identify them. Small net improvement is development evidence, no significance/holdout claim.

Baseline receipt: /home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/experiments/runs/20261107T193230405380Z-56e89ae94031/evaluation_result.json

Candidate receipt: /home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/experiments/runs/20261107T195721509694Z-cfb76df3ec60/evaluation_result.json

Rerun extraction: `.venv/bin/python research/r2_inventory_reduction_20261107/analyze.py`. Evidence: [comparison.json](comparison.json). Prerequisites: own native build + backend assertion PASS; doctor dataset hash/dependencies ready=true. Temporary direct price-rule check: 903 cases passed (reducing side at most one tick more aggressive, other side unchanged, no crossing); this is supplementary source-formula checking, not end-to-end behavior evidence. Measured replay is the behavior check.

Attribution: Dominik Huml / gpt-6.1-sol / low; replay executed centrally by lead, whose immutable receipt retains its own attribution. Central registration/catalog integration remains lead-owned; no shared runtime was edited.
