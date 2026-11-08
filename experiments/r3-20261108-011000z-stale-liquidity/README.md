# r3-20261108-011000z-stale-liquidity — Take stale touch liquidity

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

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

Not run. Decision pending. No competition submission or incumbent modification.

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 01:10 | LufyCZ / gpt-6.1-sol / high | Register exact detector, execution policy, five-run budget and controls | Not run |
