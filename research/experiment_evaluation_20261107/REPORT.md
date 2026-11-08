# Experiment evaluation — 7 November 2026

**Best measured Round 1 trading candidate: C001 InventoryMarketMaker. Best conservative alternative: C002 cap-20. Best measured prediction experiment: ridge-mid-signal, with trading benefit still unmeasured.**

This reviews existing evidence; it does not run, tune, promote or submit a new candidate. Main snapshot: `31f203342f92e420f0c7aebaf4c7fa56144e9dc3`. Concurrent work after this snapshot is outside the assessment. The local checkout contained unrelated uncommitted work, which was preserved.

## Comparable Round 1 trading results

All four runs use CSV SHA-256 `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`, train `[8661,7200000000)` microseconds, 2,646,627 events, the same frozen execution source/environment, 5 ms latency, depth 20, FIFO, engine risk 100/1000/10000, and the same account/reset convention. The repository's `compare --json` accepted this comparison. Strategy risk caps differ explicitly below. PnL and drawdown are ticks × lots, not currency.

| Candidate | Strategy cap | PnL | Sampled drawdown | Penalty | Filled IDs / lots | Ending inventory | Positive 20-minute blocks | Runtime |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **C001 default maker** | ±100 | **245,851** | 899 | 0 | 17,800 / 1,571,277 | 49 | 6/6 | 23.4 s |
| C003 inventory price skew 0.02 | ±100 | 130,019 | 1,071 | 0 | 11,475 / 1,393,512 | 2 | 6/6 | 23.0 s |
| **C002 small maker** | ±20 | **87,906** | **107** | 0 | 23,200 / 400,634 | 20 | 6/6 | 23.0 s |
| C000 no-trade | — | 0 | 0 | 0 | 0 / 0 | 0 | — | 16.0 s |

Evidence: [experiment report](../../experiments/r1-20261107-123100z-inventory-mm-audit/README.md), [original comparison](../../experiments/r1-20261107-123100z-inventory-mm-audit/compare-train.md), [block/markout diagnostics](../../experiments/r1-20261107-123100z-inventory-mm-audit/diagnostics-train.json), and [verified comparison captured for this review](comparison.json).

Original outcomes: [C001](../../experiments/runs/20261107T123523886847Z-e23134dc6c55/outcome.json), [C002](../../experiments/runs/20261107T123523886700Z-610148d71a1f/outcome.json), [C003](../../experiments/runs/20261107T123523886734Z-956a4b2f4826/outcome.json), [C000](../../experiments/runs/20261107T123523886770Z-481792756873/outcome.json). Each run retains its request, parameters and captured source.

### Decisions

1. **C001 is the lead candidate for a frozen validation cohort.** It has the largest measured comparable PnL, zero penalties and six positive train blocks. Its block PnLs are 39,934 / 36,907 / 42,619 / 40,783 / 40,757 / 44,851. The current standalone artifact is [strategies/inventory_market_maker.py](../../strategies/archive/round1/inventory_market_maker.py); the experiment exposes its constants as constructor parameters with identical default behavior. Its fill-sampled median absolute inventory is 97 and q95 is 100, so this is a high-participation strategy near its cap, despite the small observed drawdown.
2. **Keep C002 as the conservative alternative.** It retains 35.8% of C001's PnL with 20% of its position cap and 11.9% of its sampled drawdown. That is 88.1% less sampled drawdown. Both quantity and cap change; this is not a matched-risk alpha improvement or a claim about future risk. The exact candidate is the parameterized [experiment strategy](../../experiments/r1-20261107-123100z-inventory-mm-audit/strategy.py) with C002's [frozen configuration](../../experiments/configs/r1-20261107-123100z-inventory-mm-audit-C002.json).
3. **Do not prefer C003 on current evidence.** Relative to C001, price skew cuts PnL by 47.1% while sampled drawdown increases 19.1%, at the same ±100 cap. It ends closer to flat and has lower median inventory, which may be useful for another objective, but fails to improve the present profit/drawdown tradeoff.

These are development results from one tape. Six adjacent train blocks are not six independent datasets; sampled drawdown can miss intrasecond losses. The simulator's `pnl_se` does not establish significance. The markout diagnostics are signed changes in last market–market trade price, not executable future liquidation prices, and have no reported coverage/uncertainty; use them as supporting observations.

### Mechanism qualification

C001 passively quotes market touch and improves by one tick when the spread allows, reserving remaining quantity of pending/canceling orders. However, the later ridge recorder reports a one-tick spread on 93.0% of its train grid and spread ≥3 on only 0.07%. Therefore, the audit report's suggested explanation about jumping the whole queue at wide spreads is not established as the main source of profit. Actual attribution would need an improve-off ablation. This review does not run that additional experiment.

## Best prediction experiment

[Ridge-mid-signal](../../experiments/r1-20261107-125300z-ridge-mid-signal/README.md) fits the first 80 minutes of train, purges labels crossing that boundary, and evaluates the final 40 minutes of train. Scaling and coefficients are fit only on the earlier block. This is out of fit, but remains inside train.

| Horizon | Ridge R² | QI-only OLS R² | Ridge correlation | QI correlation | Evaluation samples |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.2 s | 0.1778 | 0.1371 | 0.4220 | 0.3707 | 23,997 |
| **1 s, preregistered primary** | **0.0958** | **0.0583** | **0.3112** | **0.2430** | **23,989** |
| 5 s | 0.0161 | 0.0090 | 0.1433 | 0.1140 | 23,949 |

Source: [fit-report.json](../../experiments/r1-20261107-125300z-ridge-mid-signal/fit-report.json), [fit code](../../experiments/r1-20261107-125300z-ridge-mid-signal/fit.py), [causal recorder](../../experiments/r1-20261107-125300z-ridge-mid-signal/record.py). The frozen model/source hashes are in [evidence-inventory.json](evidence-inventory.json).

The 1-second model passes its prediction criterion. It does **not** demonstrate incremental PnL. Only 7.2% of evaluation predictions exceed 0.5 tick in absolute value. Small average predicted moves do not establish a profitable taker policy, and they do not prove every thresholded taker policy impossible. Maker skew/pull is a sensible next hypothesis, subject to measured execution results.

The implemented momentum features are deviations from time-weighted EMAs (`dev1`, `dev5`), whereas the initial registration specified lagged returns (`ret1`, `ret5`). Main's follow-up report discloses that change; interpret the results as evidence for the implemented feature set. Individual coefficients are not feature ablations and do not prove which input contributes incremental trading profit. Overlapping targets and one contiguous evaluation block also limit statistical interpretation.

[Alpha-mm-combos](../../experiments/r1-20261107-125300z-alpha-mm-combos/README.md) is still planned at this snapshot. Its candidate list is not a leaderboard. Preserve its matched baseline and parity control; if execution uses the continuous-train block-5/6 PnL criterion, both candidate and baseline must share that convention. A fresh flat account on the last 40 minutes is a different comparison.

## Other experiments and archived branches

The main snapshot contains 37 experiment reports: 32 campaign nodes, the old tracker smoke, train overview, inventory audit, ridge, and alpha combinations. Most campaign entries are plans or synthetic preparation; D02 has market reconstruction evidence, and T17 verifies zero-trade accounting. Neither signal implementations nor passing synthetic tests establish economic superiority.

The review also inspected the locally available remote-tracking branch `origin/experiments/finalization-09-12-20261107` at `b4bddcb49484a7be420e79ad054beb7d9eeb32d6`, plus the earlier handoff branch at `75484c2e085073ff0c669f5363429dea4d3d7129`. These records are absent from the main working tree; no fetch or merge was performed. Links below pin the inspected revision.

| Archived experiment/family | Measured evidence | Assessment |
| --- | --- | --- |
| [One-lot passive](https://github.com/olexamatej/qminers-templated/blob/b4bddcb49484a7be420e79ad054beb7d9eeb32d6/experiments/r0-20261107-114338z-one-lot-passive/README.md) | Historical `dd4e00…` data; later development PnLs +1,182 and +1,308 vs zero, penalty 0 | Useful independent support for simple passive making, with explicit ledger/parity evidence. Not comparable numerically with Round 1 C001. |
| [Soft-25 participation gate](https://github.com/olexamatej/qminers-templated/blob/b4bddcb49484a7be420e79ad054beb7d9eeb32d6/experiments/r0-20261107-114338z-passive-inventory-skew/README.md) | Historical later-block deltas +95 / 0; first-block DD 554 → 182 | Useful risk mechanism, but failed its strict positive-delta-in-both-blocks criterion. Participation gating differs from C003 price skew. |
| [QI withdrawal](https://github.com/olexamatej/qminers-templated/blob/b4bddcb49484a7be420e79ad054beb7d9eeb32d6/experiments/r0-20261107-114338z-qi-withdrawal/README.md) | Historical train 1,515 vs 2,619 baseline; delta −1,104 | No demonstrated improvement; later validation not run. |
| [L1 OFI gate](https://github.com/olexamatej/qminers-templated/blob/b4bddcb49484a7be420e79ad054beb7d9eeb32d6/experiments/r0-20261107-114338z-l1-ofi/README.md) | Historical later deltas −569 / −585 | Underperformed the matched maker. This gate's failure does not rule out every use of OFI. |
| [Trade-flow gate](https://github.com/olexamatej/qminers-templated/blob/b4bddcb49484a7be420e79ad054beb7d9eeb32d6/experiments/r0-20261107-114338z-market-trade-flow/README.md) | Historical later deltas −610 / −493 | Underperformed the matched maker. Distinct from flow inside the new ridge model. |
| [Cost-gated IOC](https://github.com/olexamatej/qminers-templated/blob/b4bddcb49484a7be420e79ad054beb7d9eeb32d6/experiments/r0-20261107-115622z-cost-gated-ioc/README.md) | Strongest historical bucket: +0.1830 tick mid alpha, 1.3115 tick cost, −1.1286 executable return; strategy abstained | Good early rejection and reusable execution code; PnL 0 from abstention is not a profitable trading signal. |
| [QAS / learned L1 / MLOFI / repaired GLFT integration](https://github.com/olexamatej/qminers-templated/blob/b4bddcb49484a7be420e79ad054beb7d9eeb32d6/experiments/r0-20261107-123500z-integration-artifacts/README.md) | Synthetic official-CLI comparisons and engineering readiness; future-data economics pending | Working prototypes. Provisional QAS selection is not measured Round 1 superiority. |
| Queue persistence/cancel, risk valve, size robustness, offline basket, DeepLOB | Technical, blocked or planned evidence in branch catalog | No comparable positive Round 1 trading result available. Basket is outside the official single-instrument task. |

Historical sample reports and current Round 1 evidence must stay separate. [The replacement-data recheck](../data_recheck_20261107/REPORT.cs.md) already showed that the starter's trend advantage did not transfer: fixed trend probes lost on each later dataset block.

Local ignored logs contain 16 historical maker sweep results and several taker baselines. Largest sweep PnL is `q40_s005` at +136,833, followed by `q45_soft90` +132,493 and `q40` +126,071. Their metadata names mutable `data/sample.csv`, without a canonical input hash, locked window or frozen strategy in those run directories. The same path also has outputs with different terminal prices. These results are promising historical development leads, not verified peers for the Round 1 table. Local TrendFollower −531, Kronos −401, momentum ablation −180 and SignalTaker 0 likewise do not establish a better current candidate. This review records their file/hash identities without promoting or rewriting them.

## Holdout discrepancy that affects final selection

The current briefing/split document reserves Round 1's suffix. However, the inspected archived branch contains two reports explicitly disclosing whole-tape economic access for exactly the same `362e8208…` hash:

- [Executable hindsight IOC](https://github.com/olexamatej/qminers-templated/blob/b4bddcb49484a7be420e79ad054beb7d9eeb32d6/experiments/r1-20261107-122133z-executable-hindsight/README.md): +285,229 PnL, zero ending inventory/penalty, using future quotes through timestamp 11999.999025 s.
- [Static hindsight bound](https://github.com/olexamatej/qminers-templated/blob/b4bddcb49484a7be420e79ad054beb7d9eeb32d6/experiments/r1-20261107-121554z-pnl-bound/README.md): 1,543,548,883 flat-ending relaxed upper bound, explicitly inspecting the whole tape.

These are lookahead benchmarks, not causal candidates, and are excluded from the strategy ranking. The +285,229 figure also covers a different duration from C001's train result. The available records establish reported prior full-tape access by another workflow; they do not establish which information was shared with each researcher. Consequently, this review cannot certify a team-wide unseen validation/test suffix. This does not erase C001's train result or prove that its code used future information. Preserve the locked boundaries, disclose the access, and treat future public-suffix results as development evidence unless independence can be established. A clean generalization claim needs genuinely uninspected data.

## Recommended priority

1. Carry **C001 and C002** into any agreed, frozen, budgeted development-validation cohort. Define numerical risk limits and the selection rule before scoring. No validation slots were consumed by this review.
2. Finish the registered **alpha-mm-combos** ablations against C001. Prove PnL benefit with the same risk/account convention before ranking a signal-enhanced maker above C001. Keep a size/ladder improvement separate from a prediction improvement.
3. Preserve the one-lot/soft25, lifecycle, causal recorder and cost-gated IOC mechanics. Deprioritize unchanged QI/OFI/flow gates, generic trend takers and unmeasured larger models until a new mechanism warrants a registered test.
4. Resolve and disclose the known holdout-access discrepancy before claiming unseen performance or choosing a final candidate. Research results do not authorize a competition submission.

## Verification performed

Re-ran the repository's read-only comparison of C001/C002/C003 against C000; it passed compatibility checks. Verified captured run source hashes, paired result metrics, block-PnL sums, report/source identities and the original standalone maker hash. Inspected ridge fitting/sampling code and its reported feature-definition deviation. Read archived branch reports from Git objects, without changing the checkout or executing their oracle tools. No new market backtest, training, validation/test replay, network publication, submission or strategy edit was performed.
