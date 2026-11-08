# Zx12 — causal drift surcharge on countertrend takes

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
| ID / round | r2-20261107-221349z-zx12-cascade-hurdle / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Branch | experiments/r2-20261107-221349z-zx12-cascade-hurdle |
| Parent | Original frozen HB8; Zx11 failed quality/consistency gates |
| Baseline | HB8 e1cfb6f5…c257, fixed availability67us, fresh same-evaluator remote control |

## 1. Hypothesis

Countertrend takes during persistent directional motion need more predicted surplus. Only add0.35tick to the original active take hurdle when abs(drift)>=.35 and pred*drift<0. Apply before the existing scalar calibration division: th=(.9+surcharge)/cal_r. No passive throttle, inventory changes, altered alpha, drift or threshold sweep.

Drift definition fixed before measurement: absolute tape100ms grid, last valid market-only midpoint at each grid endpoint. Process grid timestamps strictly before current callback, so all same-timestamp updates are included; no interpolation/backfill from a future quote. Start at the ceiling grid of the first score callback with current mid as a deterministic initial anchor. Zero-order hold between market events. EWMA numerator is signed adjacent100ms mid increment in ticks, denominator is absolute increment in ticks, both half-life30s and alpha=1-exp(-ln(2)*.1/30). Initialize both0, denominator floor .01tick per100ms interval. Drift=numerator/max(denominator,.01), bounded[-1,1]. These are explicit local design units, not unverified values borrowed from the missing original proposal. Features/state reset per fold; no pre-score strategy warmup.

Acceptance: aggregate PnL>=+1%, >=4/5 positive deltas, no higher penalty/worse worst fold; drawdown worsening>5% is risk tradeoff. Also higher net IOC1s VW fill markout, at least20 matured matches/1000lots in each batch and100 candidate callbacks whose raw prediction passes the old threshold but is blocked by the surcharge. Callback count is an opportunity diagnostic, not a count of orders or independent samples; depth/cooldown eligibility remains original. No events/insufficient fills means inconclusive. Budget exactly two remote5-fold batches, no variants.

R2 SHA88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4 train[67,3600000000)us, expanding5/.375, fixed original available67us, embargo0, account/features/online reset; market/FIFO prefix without strategy callbacks. T1 not evaluated. Yx3 early-crash report has a different20-fold .05 schedule, first180s unscored, and no cascade artifact; it is not reusable evidence for this mechanism. Historical volatility/spread gate reports use different mechanisms/models/plans. No first15-minute survival claim, validation/test, active change or submission.

## 2. What works and how

Proposed CASCADE_HURDLE=.35 flag (0 disables), CASCADE_THETA=.35,100ms grid and30s half-life. Drift updates use only past market mids. Keep full original forecast stack, scalar calibration and quotes. Log grid updates, signed/absolute EWMA, max abs drift, surcharge/threshold-crossing callbacks and300s drift snapshots through existing runner strategy stats. Existing execution observer supplies net IOC markout. Test fixed-grid invariance to extra equal-price callbacks, units/bounds/floor, directional hurdle, and exact disabled native orders/trades.

## 3. Actual results

**NEPOTVRDENÉ / not run.** Decision pending. No inherited rejected parameters.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07T22:13:49.930890+00:00 | LufyCZ / gpt-6-astra / xhigh | Preregistration | not run |
