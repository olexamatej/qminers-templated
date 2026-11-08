# R2 HB5 single take-gate ablations

Experiment: `r2-20261107-195500z-take-gates`.
Question registered before measurement: does HB5 lose profit by refusing takes?
Each candidate changes exactly one constant: TSL_MIN_US 100000→0, OPPQ_LO 30→0, CAL_MODE 1→0. Historical forecast, ENTRY_U=-.2, TAKE_TH=.85 and all other policy remain fixed.

Protocol: R2 CSV 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4, train [67,3600000000)us, five expanding folds, initial fraction .375, fit fixed, model available 67us. No validation/test. Compare matched fixed HB5 existing receipts only after source/settings identity checks.

Criterion: higher total PnL, >=3 paired fold wins, no worse worst fold or aggregate penalty. Otherwise defer; this does not establish significance or authorize promotion.

Attribution: configured Git team member; gpt-6.1-sol, low effort. Results: not run. Central registration and replay capacity requested from lead.

Preparation: preflight_checks.json verifies each variant differs in one constant and baseline hash f2747b98c75305e9d73efcecb9fdb62bce862259ee73be3e5bfa43cc7609bd58. Isolated runner copies lead source, not binaries or venv. Shared interpreter is read-only dependency provider because new uv dependency download failed DNS; native is rebuilt locally.

## Actual results

Measured centrally by Dominik Huml / claude-opus-5-5 / high; independently extracted and checked by Dominik Huml / gpt-6.1-sol / low. Reused completed exact experiments instead of repeating them. Baseline `20261107T193230405380Z-56e89ae94031`: PnL 14498.87, penalty 545.13, fills 4654, lots 464402, worst fold -27092, sampled drawdown 42910.

| Variant | PnL | Delta | Fold deltas | Penalty | Fills / lots | Decision |
|---|---:|---:|---|---:|---|---|
| cal0 | 25447.87 | 10949.0 | [1159.0, 0.0, 2062.0, 1937.0, 5791.0] | 695.13 | 4852 / 495038 | uncertain: penalty +150 |
| oppq0 | 14103.87 | -395.0 | [-166.0, 136.0, -36.0, -329.0, 0.0] | 595.13 | 4704 / 464158 | defer |
| tsl0 | 27052.35 | 12553.48 | [92.0, 6680.35, 6366.13, -371.0, -214.0] | 371.65 | 4753 / 473896 | continue |

TSL0 meets the preregistered criterion (3/5 wins; worst fold and penalty improve). CAL0 improves profit in 4 folds with one tie, but fails the penalty criterion. OPPQ0 adds filled order IDs while decreasing lots and profit: fill count alone is not a quality measure. These policy ablations show net economic effects of removing gates; they do not identify individual rejected takes as profitable counterfactual trades, because later inventory, orders and fills change. No combined-gate claim or promotion.

Risk gaps: fold2 remains negative for all variants; fold terminal inventory/markout and reset sensitivity remain; sampled drawdown is not continuous maximum drawdown; no fill-level risk decomposition or statistical significance estimate. No validation/test opened. CAL invariant checked structurally on measured captured source, not via sampled telemetry: init=1 and sole later writer unreachable with CAL_MODE=0 in cold-start runs.

Verification: `python3 research/r2_take_gates_20261107/analyze_receipts.py` and `check_cal_invariant.py` passed. Every other strategy AST node and every other frozen runner/simulator source hash matches baseline; exact evaluation, dataset registration, timeout and execution settings match. Native built locally and own import module asserted; economic measurements reuse central native receipts. Dataset full-byte SHA-256 verified without inspecting suffix rows.

Evidence (original immutable central runner records):

- [cal0 request](/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/experiments/runs/20261107T195628230357Z-949dfb2f93e2/request.json), [outcome](/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/experiments/runs/20261107T195628230357Z-949dfb2f93e2/outcome.json); runtime 47.646441588003654s.

- [oppq0 request](/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/experiments/runs/20261107T195628235477Z-9c3748aa9b77/request.json), [outcome](/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/experiments/runs/20261107T195628235477Z-9c3748aa9b77/outcome.json); runtime 48.45354375097668s.

- [tsl0 request](/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/experiments/runs/20261107T195628249786Z-b97c04caa0f2/request.json), [outcome](/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/experiments/runs/20261107T195628249786Z-b97c04caa0f2/outcome.json); runtime 52.90090584103018s.

Compact outputs: [results.csv](results.csv), [receipt_checks.json](receipt_checks.json), [cal_invariant.json](cal_invariant.json), [dataset_identity.json](dataset_identity.json). Central catalog/runtime integration remains lead-owned.
