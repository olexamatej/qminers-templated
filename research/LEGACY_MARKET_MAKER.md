# Historical sample market-maker research

These files preserve the development of the current [inventory market maker](../strategies/archive/round1/inventory_market_maker.py). They were recovered from the local pre-pull stash `2dbb650` / untracked snapshot `48b59e3`, authored under LufyCZ at 2026-11-07 12:07:48 UTC. Before the data-path adjustment below, every file exactly matched that snapshot. This identifies checkout provenance, not whether a person or assistant wrote each line.

**The recorded results concern the old sample, not current Round 1.** The original research used dataset `dd4e00e281abe50c9a19e16c147ccbc0b5b69835fee567f00136402ef1e01d08`, historical windows ending at 5750 seconds, and already observed holdouts. The current [Round 1 comparison](../experiments/r1-20261107-125907z-legacy-mm/README.md) separately reproduced +154944 PnL for the original policy and +245851 for the current policy on train only. Validation and reserved test remain closed.

| Files | Reusable purpose |
| --- | --- |
| [baseline_market_maker.py](baseline_market_maker.py) | Original single-order, 100-lot, ±100 inventory control. Exact measured copies also live in the Round 1 experiment. |
| [rules_candidate.py](rules_candidate.py) | Experimental replenishment, inventory skew, quote hysteresis, depth imbalance and OFI alternatives; these signal variants are not established Round 1 improvements. |
| [measure_markouts.py](measure_markouts.py) | Quantity-weighted fill markouts, causal quote alignment and an embedded self-check. |
| [markout_audit.md](markout_audit.md), [markout_results.json](markout_results.json) | Historical baseline measurement and its exact strategy source. |
| [train_strategy.py](train_strategy.py), [strategy_tuning.csv](strategy_tuning.csv), [strategy_results.json](strategy_results.json) | Original 48-candidate search and recorded results. |
| [audit_experiments.py](audit_experiments.py), [rule_audit_results.json](rule_audit_results.json), [trading_rule_audit.md](trading_rule_audit.md) | Follow-up execution/signal trials, selected capacity policy and mechanics audit. |

The current strategy already includes the selected capacity-replenishment mechanism. Keep these alternatives and failed trials as evidence, rather than treating their presence as promotion or rerunning a search against Round 1.

Legacy scripts remain at their original paths so their imports and source references resolve. Their historical log directories, output defaults and splits are unchanged. `train_strategy.py` now defaults to `data/sample_v2.csv` after the user-requested file move; the sample stays ignored and is not uploaded. Old reports retain their original text and may refer to obsolete README sections or machine-local wiki paths. Recorded source hashes describe the historical run, not today's edited script.

For new work, use [the registered experiment workflow](../experiments/WORKFLOW.cs.md) and [locked Round 1 splits](../experiments/ROUND1_SPLITS.cs.md). Do not point these legacy scripts at Round 1: `measure_markouts.py` reads `logs/strategy-research/fit.csv`, and default outputs can replace historical files. Preserve the originals and register adapted diagnostics as a new experiment.

The markout calculation can be checked without market data:

```sh
uv run --no-sync python research/measure_markouts.py --self-check
```
