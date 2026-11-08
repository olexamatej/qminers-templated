# r3-20261108-011000z-stale-liquidity — Take stale touch liquidity

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T011459270318Z-8de44aac0fd6](../runs/20261108T011459270318Z-8de44aac0fd6/outcome.json) | r3-stale-liquidity-baseline | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 165590 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33118 | 4415.73 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14569.0; F2: 33737.0; F3: 62276.0; F4: 17996.0; F5: 37012.0 |
| [20261108T011500255139Z-9bb868f81a77](../runs/20261108T011500255139Z-9bb868f81a77/outcome.json) | r3-stale-liquidity-disabled | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 165590 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33118 | 4415.73 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14569.0; F2: 33737.0; F3: 62276.0; F4: 17996.0; F5: 37012.0 |
| [20261108T011531478802Z-1bb0b73bef9c](../runs/20261108T011531478802Z-1bb0b73bef9c/outcome.json) | r3-stale-liquidity-agefree | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 161406 | 6623 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 32281.2 | 4304.16 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14355.0; F2: 32587.0; F3: 60646.0; F4: 17863.0; F5: 35955.0 |
| [20261108T011531880242Z-52098aa1bffe](../runs/20261108T011531880242Z-52098aa1bffe/outcome.json) | r3-stale-liquidity-mirror | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 142671 | 6623 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 28534.2 | 3804.56 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 12847.0; F2: 29406.0; F3: 53453.0; F4: 14856.0; F5: 32109.0 |
| [20261108T011532603514Z-c0eecd71018e](../runs/20261108T011532603514Z-c0eecd71018e/outcome.json) | r3-stale-liquidity-aged | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 165511 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33102.2 | 4413.63 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14569.0; F2: 33757.0; F3: 62255.0; F4: 17943.0; F5: 36987.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| Member / model / effort | LufyCZ / gpt-6.1-sol / high (session detected) |
| Round / branch | 3 / `experiments/r3-20261108-011000z-stale-liquidity` |
| Parent | [joint6](../runs/20261108T004538745514Z-085af8d52af4/request.json), source SHA-256 `1d9c33c2a5b30aadfb3c16cf7286706fa8ad68f1566db360999a097df3dbb780` |
| Dataset | [R3 locked train](../datasets/1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15.json), [rules](../ROUND3_SPLITS.cs.md) |
| Sources | [past failed naive snipers](../r2-20261107-205200z-insert-fair-jump-mm/README.md), [jump limitations](../FUTURE_STRATEGIES.md), [pressure/spread hurdle](../r3-20261108-003623z-pressure-lifecycle/README.md), [weak trade predictor](../r3-20261108-004800z-trade-history/README.md) |
| Implementation | Byte-preserved baseline.py, augmented standalone strategy.py; compact execution observer |

## 1. Hypothesis

When an older best-price order remains while newly posted quotes imply a better fair price, taking that order earns incremental executable profit. This tests price misalignment, not the ability to predict the next trade. Assume the user-described bot exists; the public feed cannot identify which participant owns a quote.

A causal detector estimates fair as half the sum of median fresh bid prices and median fresh ask prices in the trailing 100ms, with at least two inserts on each side. Fresh means a newly visible market order with numeric ID above all previously observed market IDs, not an old order returning into the 20-tick window. ID arithmetic is used only to distinguish newly posted orders, never as participant identity. The first snapshot is warm-up, not a batch of fresh inserts.

An old quote has remained continuously visible for >=100ms; this is a lower bound on age. Require >=50% of opposite-touch lots to meet that lower bound. Buy if fair-ask>=1 tick; sell if bid-fair>=1. Spread <=4 ticks; 200ms detector warm-up, 50ms between extra submissions, at most 25 lots, no limit-price slippage. Fresh/age state resets on invalid book or >1s callback gap; own pending orders remain tracked.

Fixed budget: five native expanding-WF evaluations: exact parent, augmented disabled parity control, aged detector, age-free ablation, and mirrored-fair direction control. Only the stated age threshold and direction differ between enabled variants. No sweeps or threshold changes after outcomes. Same five folds, initial train fraction .375; inherited historical weights fixed and available before R3 (`--fit fixed --model-available-us 1`). No new model fitting. Each account/detector is cold at fold start, market/FIFO reconstructed from prefix. Validation/test remain closed.

Success: >=2% aggregate net PnL improvement over the newly replayed parent, >=3/5 paired wins, penalty and maximum sampled fold drawdown no higher than parent, and aggregate PnL greater than both enabled controls. Disabled must reproduce full metrics, curve hashes, ordered action/private-event digests. Failure closes this screen; a weak result is not promotion. Train is already exposed development evidence, including prior descriptions, weak flow forecasts, and old strategy outcomes. R1/R2 studies are historical context only, not new research data.

## 2. Proposed execution and evidence

Extra IOC takes have their own purpose tag. Cancel same-side passive quotes before taking and suppress their replenishment while a valid signal persists. Count remaining quantities in **all** same-side own orders, including sends and pending cancels, against `100-sign*inventory`. Wait for cancellation confirmation if capacity is occupied. Never add extra size while an unwind is active or inventory is outside the band. Use the ordinary private-fill handler exactly once; preserve parent quote/take/jump/unwind and latency behavior otherwise. Existing parent risk races remain inherited and must be reported, not silently treated as fixed.

Track all visible order births conservatively; fresh-center prices come from observed inserts only. No actual cancellation timestamp, hidden book, future data, bot ID or unfilled IOC request is used. Insertion history may include quotes later canceled; that is a possible failure mode. The estimated fair can be biased by asymmetric quote placement and is not ground truth.

A small optional observer mapping names the existing order purposes and the added stale-take purpose without changing decisions. Preserve per-sleeve requested/filled lots, 1s fill markout (censored at EOF), terminal valuation, total PnL and risk. Markout is diagnostic, not round-trip realized profit. Paired total-strategy PnL is the economic test; sleeve accounting is not causal incremental attribution. Tests cover age/freshness/depth reveals, sign symmetry, capacity during pending cancels, 25-lot cap, empty/gapped books, new-purpose observer classification and disabled parity.

## 3. Results

All five native five-fold runs completed. The aged selector did **not** improve total strategy PnL and is **archived for promotion**. The prior trade-arrival classifier is not used by this detector.

| Policy | Net PnL | Delta vs parent | Positive folds | Penalty | Max sampled fold DD | Extra stale lots | 1s stale-fill markout, ticks/lot |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Exact parent](../runs/20261108T011459270318Z-8de44aac0fd6/request.json) | 165590 | 0 | — | 500 | 6598 | 0 | — |
| [Augmented disabled](../runs/20261108T011500255139Z-9bb868f81a77/request.json) | 165590 | 0 | — | 500 | 6598 | 0 | — |
| [Aged quotes](../runs/20261108T011532603514Z-c0eecd71018e/request.json) | 165511 | **−79 (−0.048%)** | 1/5 | 500 | 6598 | 607 | **+0.507** |
| [No age filter](../runs/20261108T011531478802Z-1bb0b73bef9c/request.json) | 161406 | −4184 | 0/5 | 500 | 6623 | 4787 | −1.900 |
| [Mirrored fair](../runs/20261108T011531880242Z-52098aa1bffe/request.json) | 142671 | −22919 | 0/5 | 500 | 6623 | 19390 | −2.869 |

Aged paired PnL deltas: **0, +20, −21, −53, −25**. This fails the predeclared aggregate gain and fold-consistency requirements even though penalty/drawdown match the parent and both enabled controls perform worse. No further settings were measured.

### What the fills show

The aged policy submitted 26 extra IOC orders requesting 607 lots; all 607 filled in 36 matches. Their marked quantity is 607 lots and the sum of one-second signed markouts is +307.5 ticks-lots, giving +0.5066 ticks/lot. The age-free control submitted 308 orders/4854 lots, filled 4787, and marked 4778; the mirrored control submitted 791 orders/19453 lots, filled 19390, and marked 19315. Missing EOF marks are censored, not treated as zero.

Thus the age-filtered executed cohort had better subsequent prices in this screen. These are fill-conditioned, overlapping marks from just 26 orders, and the controls change execution paths and inventory. They do not establish an independently profitable bot-specific edge. The fresh quote center is an estimate, not observed latent fair value; the IOC targets an age-dominated price level, not a named participant's individual order.

A one-second midpoint markout includes entry spread cost but omits an actual exit, its spread/slippage, subsequent inventory decisions and missed parent trades. The stronger evidence is paired total-strategy PnL: it falls by 79. Purpose-level terminal accounting reconciles gross PnL, but is not causal sleeve-profit attribution.

The detector recorded 47,351 candidate **callbacks**, of which 45,908 reached a capacity wait. These are repeated observations, not distinct opportunities. The wait counter combines inventory occupancy and resting/pending order reservations; it does not identify pending cancels alone. Removing the age filter trades much more and loses 4,184 overall, so simply widening entry is not supported. Allocating inventory specifically to this signal would be a separate hypothesis with an explicit opportunity-cost control, not a tuning extension of this failed screen.

### Verification and reproduction

[summary.json](summary.json) retains per-fold results, purpose counts/marks, exact source/analysis hashes and the failed criterion. [parity.json](parity.json) verifies the disabled control reproduces the exact parent on every full economic metric, PnL curve hash, ordered action digest and ordered private-event digest. Both reproduce the known parent 165590 PnL. [comparison.json](comparison.json) is the runner's accepted compatibility comparison. Every run retains original request, source bundle, fits, metadata, outcomes, curves, execution traces and compact purpose diagnostics.

Thirteen policy checks plus the existing execution-observer regression pass. Synthetic native checks cover both disabled parity and an enabled IOC sent at 200000us that fills exactly 25 lots at 205000us; they establish timing/integration, not profit. Source bundles, all fold output hashes, train scope, native backend and purpose accounting residuals were verified by [summarize.py](summarize.py). Existing observer behavior remains unchanged when no explicit purpose map is supplied.

Registered config IDs are `r3-stale-liquidity-{baseline,disabled,aged,agefree,mirror}`. Example:

```bash
QMINERS_FOLD_JOBS=1 python experiment.py run \\
  --config experiments/configs/r3-stale-liquidity-aged.json \\
  --fit fixed --model-available-us 1 --observe-execution
PYTHONPATH=tests:. python -m unittest tests.test_stale_liquidity \\
  tests.test_execution_observer -q
```

The shared native build was restored with `uv run --extra native python build_native.py`. Runtime baseline/disabled/aged/agefree/mirror: 41.72 / 41.03 / 76.55 / 76.92 / 77.37 seconds with one fold worker each; candidates overlapped in wall time. These are development results only. No new fits, validation/test access, private-data claim, competition submission or incumbent policy change.


| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 01:10 | LufyCZ / gpt-6.1-sol / high | Register exact detector, execution policy, five-run budget and controls | Not run |

| 2026-11-08T01:20:27.602728+00:00 | LufyCZ / gpt-6.1-sol / high | Five native WF runs and source/output/accounting audit | Aged −79 vs parent, 1/5 positive; extra fills +0.507 ticks/lot at 1s; archive for promotion |
