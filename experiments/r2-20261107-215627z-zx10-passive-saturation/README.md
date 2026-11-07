# Zx10 — saturate passive forecast shift only

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-215627z-zx10-passive-saturation / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Branch | experiments/r2-20261107-215627z-zx10-passive-saturation |
| Parent | Original HB8; [Zx9](../r2-20261107-214320z-zx9-huber-gate/README.md) did not meet4/5 gate |
| Baseline | Fixed original HB8 e1cfb6f5…c257; fresh same-source remote control |

## 1. Hypothesis

Saturating the passive-only fair shift reduces extreme quote moves, preserving profitable queue residence. Exactly one intervention: fk*.9*tanh(pred/.9) instead of fk*pred in passive fair value. Raw forecasts, IOC thresholds, calibration, sizing and inventory logic remain unchanged. PASSIVE_SAT_C=.9;0 disables exactly. No hurdle or c sweep.

Acceptance: total PnL>=+1%, >=4/5 positive paired deltas, penalty no higher, worst fold no lower; >5% sampled drawdown deterioration is risk tradeoff. Mechanism: volume-weighted actual-maker1s fill markout improves>=.03 tick, with>=100 matured maker matches per batch. Queue residence is measured with censoring, no assumption that longer is always better. Budget two complete remote5-fold batches plus two frozen first-score-window observer parity replays. No extra variants.

R2 SHA88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4 train[67,3600000000)us, expanding5/.375, fixed weights available67us, embargo0, reset account/features/online calibration and prefix-only book reconstruction. T1 not evaluated; public data exposed; no validation/test/submission.

Existing evidence: Zx1/3/4/6–9 and historical R1 hb-execution report/diag.py read. R1 cannot be reused as R2 evidence. No available ZB8x report/branch found; none overwritten. Historical diag.py demonstrates order-age diagnostics but uses another plan/model and large arrays; extend current compact observer.

## 2. What works and how

Proposed PASSIVE_SAT_C changes only passive fair-price expression. No predicted output is overwritten. Test off equality, saturation bound, and raw take signal under controlled state.

Evaluator telemetry adds actual liquidity-role maker/taker classification from public Trade.maker_owner/taker_owner, separately from LIMIT/IOC type. Net markout=side*(last valid market-only mid at fill+1s - fill_price), including same-timestamp updates; no second spread subtraction. Do not sum two views of the same fills. Public trades consumed once per snapshot. Native EOF pending-order fills without a later public callback counted as liquidity-unobserved, not invented role labels.

Residence: first ACCEPTED timestamp per LIMIT; modify preserves origin. Completed lifetimes end at terminal private fill/cancel; live EOF orders are censored separately. Actual-maker fill age uses concrete maker_order_id and first acceptance, event- and lot-weighted; missing origin counted. This measures residence at the order price, not continuous market-touch presence. Telemetry stays outside strategy; native/reference checks and frozen full logs verify neutrality.

## 3. Actual results

**NEPOTVRDENÉ / not run.** Decision pending. No composition with rejected parameters.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07T21:56:27.732436+00:00 | LufyCZ / gpt-6-astra / xhigh | Preregistration | not run |
