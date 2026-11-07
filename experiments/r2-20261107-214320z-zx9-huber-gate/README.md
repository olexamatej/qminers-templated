# Zx9 — Huber loss for the existing expert gate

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
| ID / round | r2-20261107-214320z-zx9-huber-gate / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Branch | experiments/r2-20261107-214320z-zx9-huber-gate |
| Parent | Original frozen HB8; [Zx8](../r2-20261107-212912z-zx8-winsor-target/README.md) failed fixed-control risk gates |
| Baseline | HB8 e1cfb6f5…c257, fixed artifact available67us; fresh same-evaluator remote control |

## 1. Hypothesis

Cap tail-error influence in the relative expert-loss comparison, preserving every other gate and policy parameter. Huber delta1.5 uses twice the conventional Huber loss so inlier squared errors retain their original scale: e² for abs(e)<=1.5, otherwise3*abs(e)-2.25. This scalar normalization is explicit; no delta/deadband/time sweep. Off flag uses exactly the original squared operation. Do not change skill calibration or reported raw forecast squared errors.

Primary criterion: total PnL>=+1%, >=4/5 positive paired deltas, no greater penalty/worse worst fold; >5% drawdown deterioration is risk tradeoff. Mechanism: no increase in summed discrete gate-region transitions, lower pooled sampled tail final-prediction MSE, and higher volume-weighted net IOC1s markout. Require>=100 matured abs(pred)>=.9 samples per compared fold and>=20 matured IOC matches/>=1000 lots per batch, otherwise inconclusive. These events are overlapping development observations, not independent significance evidence. Budget two complete remote five-fold batches and two frozen first-score-window off/on forecast-observer parity replays. No sweep or inherited rejected fits.

R2 SHA88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4, train[67,3600000000)us, expanding5/.375, fixed model availability67us, embargo0, no offline fit. Accounts/online features/losses reset; FIFO reconstructed without prior callbacks. T1 not evaluated; public data explored; no validation/test/submission.

## 2. What works and how

Proposed standalone flag EXPERT_HUBER. Only the two expert EWMA innovation loss terms change. Matured label convention, EXPERT_TAU120, deadband.05, temperature.02, warmup60s, sampling100ms and skill settings remain original. IOC/passive execution and weights untouched. Disabled flag must reproduce original predictions/state, including tail cases; maturation strictly after endpoints includes same-timestamp rows.

Forecast observer adds sampled squared and Huber2 losses for selected prediction, calibrated U blend and R expert, both all-label and abs(finalpred)>=.9 tail subsets. These are sampled diagnostics, not the gate's exact 100ms EWMA. Explicit source/schema and counts; same raw targets, EOF excluded. Existing execution observer supplies net IOC fill markout. Fresh control plus frozen full logs verify added telemetry neutrality.

## 3. Actual results

**NEPOTVRDENÉ / not run.** Decision pending. Next independent parent stays original HB8 unless all gates pass.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07T21:43:21.192517+00:00 | LufyCZ / gpt-6-astra / xhigh | Preregistration | not run |
