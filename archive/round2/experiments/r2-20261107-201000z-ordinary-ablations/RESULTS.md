# Ordinary execution benchmark results

**The IOC gate ablation is the demonstrated train-benchmark improvement.** Disabling the three legacy IOC gates raises PnL from **32702.87 to 41820.00 (+27.88%)**, wins all five paired folds, and reduces maximum fold sampled drawdown from **15795 to 13263**. Four of five candidate folds are profitable; fold 2 still loses -3403.

Attribution: LufyCZ / gpt-6.1-sol / xhigh. [Registration, parameters and acceptance rule](README.md), [compatibility-checked comparison](comparison.json), [all outcomes and acceptance checks](screen.json), [exact copy parity](parity.json), [verification](verification.json), [selected candidate recipe](selected.json).

![PnL and drawdown across all registered variants](benchmark.png)

## Conditions and comparability

Required Round 2 train-only expanding walk-forward, five ~450-second reset accounts, total 2249.999959 scored seconds (37.5 minutes), [1350.000041,3600) s. Prefix book/FIFO replay, cold strategy/feature/calibration state at each start. The new slow reversal gets its 30-second warm-up inside each scored window. These are sums of reset accounts, not continuous full-Round-2 totals.

Every policy uses the identical fixed original HB5 forecast, explicitly --fit fixed --model-available-us 67. We isolate execution policy changes; no coefficients are refitted and no new model fitting occurs. The literal weights predate Round 2. Extra embargo is irrelevant to this fixed-weight test; no coefficient-OOS fitting claim is made. Native engine, latency 5 ms, public depth 20, penalty-free inventory +/-100, potential-position ceiling 1000, penalty 10000/s. All variants share the reference's strategy cap of 50 lots; original HB5's 100-lot cap is context only.

The modified strategy's disabled-controls copy matched **every original SimulationResult field in all five folds** against the untouched HB5-R2 file. Eight seam tests passed, including cancellation reservation and exact as-of reversal timing. Captured source hashes, backend, plan, fixed receipts and train boundaries were checked in all 55 folds; the repository compare command accepted the common conditions. The optional native build cache and parallel folds are execution optimizations, not new scoring protocols.

## All measured outcomes

| Candidate / evidence | PnL | Delta vs reference | Max fold sampled DD | Penalty | Paired wins | Positive folds | Registered criterion |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [HB5-R2 reference](../runs/20261107T201253322077Z-916b8ea2e976/outcome.json) | 32702.87 | +0.00 | 15795 | 395.13 | 0/5 | 4/5 | control |
| [Original HB5 (100-lot cap)](../runs/20261107T201347937076Z-453b0c992d42/outcome.json) | 14498.87 | -18204.00 | 42910 | 545.13 | 3/5 | 3/5 | control |
| [Quote filter 0.1](../runs/20261107T201347932335Z-f6856cfc8493/outcome.json) | 23898.87 | -8804.00 | 11775 | 345.13 | 1/5 | 4/5 | not supported |
| [Quote filter 0.2](../runs/20261107T201347932462Z-665b6ce80137/outcome.json) | 30340.87 | -2362.00 | 10988 | 345.13 | 1/5 | 4/5 | not supported |
| [Remove IOC time gate](../runs/20261107T201358899810Z-9281e33c6d2a/outcome.json) | 36922.00 | +4219.13 | 13307 | 150.00 | 2/5 | 4/5 | not supported |
| [Remove IOC depth gate](../runs/20261107T201358951140Z-dba715a1b0f0/outcome.json) | 32792.87 | +90.00 | 15789 | 395.13 | 3/5 | 4/5 | not supported |
| [Remove IOC calibration gate](../runs/20261107T201359138329Z-bfcb7ad39a84/outcome.json) | 37736.87 | +5034.00 | 15795 | 395.13 | 4/5 | 4/5 | supported |
| [Remove all three IOC gates](../runs/20261107T201407761468Z-442edae6e6f8/outcome.json) | 41820.00 | +9117.13 | 13263 | 150.00 | 5/5 | 4/5 | supported |
| [Slow reversal 0.02](../runs/20261107T201408532730Z-832e7a1ab4f9/outcome.json) | 26114.87 | -6588.00 | 18225 | 395.13 | 0/5 | 4/5 | not supported |
| [Slow reversal 0.05](../runs/20261107T201409051654Z-8849e33ffc07/outcome.json) | 21624.87 | -11078.00 | 18291 | 395.13 | 0/5 | 4/5 | not supported |

The parity copy is an additional measured control, with exactly the reference's 32702.87 PnL and every fold metric equal. No failed economic runs occurred; the pre-measurement unit fixture correction is recorded in the report. All 11 configurations and 55 folds completed.

## Interpretation of each idea

**Quote selection:** Q20 trades less and lowers maximum sampled drawdown by about 30%, but earns 7.2% less and wins only one fold. Q10 loses more profit. The historical forecast-alignment markouts did not translate into higher realized PnL when we constrained orders and preserved reduction exits. Changed queue position, foregone fills and inventory paths matter. This risk/profit trade-off remains a reusable mechanism behind ADD_QUOTE_TH, but it fails the predeclared improvement rule.

**Individual IOC gates:** removing calibration adds 5034 PnL (+15.4%), winning four folds with the fifth unchanged, at identical penalty and maximum drawdown. Removing the post-price-change time gate adds 4219 but wins only two folds, so it fails the paired-consistency rule. Removing the minimum-depth gate adds only 90, too little to satisfy the improvement threshold. No gate is declared universally harmful; these are results on this fixed policy and exposed public tape.

**Joint IOC ablation:** removing all three increases every paired fold's PnL. Compared with removing calibration alone, the additional gates interact with execution/order paths; do not add individual deltas as if independent. Total traded volume rises from 243036 to 259334 lots (about 6.7%), while penalties fall from 395.13 to 150. This is higher realized simulated PnL, not merely a post-fill markout estimate.

**Slow reversal:** both strengths lose to the reference in every fold; 0.02 earns 20.1% less and 0.05 earns 33.9% less, with higher drawdown. The descriptive 30-second reversal association was insufficient to justify this bounded passive-price adjustment. This rejects these two implementations/settings, not every possible slower forecast.

## Paired best-candidate folds

| Fold | Reference PnL | IOC-all PnL | Delta |
| --- | ---: | ---: | ---: |
| 1 | 10965.00 | 11288.00 | +323.00 |
| 2 | -6103.00 | -3403.00 | +2700.00 |
| 3 | 3048.87 | 5755.00 | +2706.13 |
| 4 | 10992.00 | 11967.00 | +975.00 |
| 5 | 13800.00 | 16213.00 | +2413.00 |

Only the IOC family independently passes. Therefore the registered conditional cross-family combination is not run; there is no evidence to justify adding the unsuccessful quote/reversal interventions to it. The stronger IOC-all result is the retained candidate.

## Decision, reproducibility and limits

Archive the completed comparison as research evidence; keep IOC-all's published candidate JSON and exact parameter/source identity for a future frozen confirmation. There is no active-strategy promotion or competition submission. The experimental strategy defaults still reproduce the reference; **use the selected published candidate's parameters**, rather than assuming strategy.py's default constructor is the winner.

All attempts live in central experiments/runs records linked above, with commands, source snapshots, environment, attribution, fit receipts, per-fold original results/metadata and PnL curves. All candidates use the same current evaluator source. Earlier historical baseline totals are context, not mixed into the compatibility comparison. The 32.7k reference was previously selected, and its public-data selection history remains a limitation.

No new validation/test or full-tape run was performed. Removing safeguards that helped on Round 1 may weaken transfer to private conditions. This suite establishes an improvement on the registered train benchmark, not independent generalization. One negative fold remains. The ordinary-price analysis used hindsight exclusions, but none of those exclusions enters these trading policies or scores.
