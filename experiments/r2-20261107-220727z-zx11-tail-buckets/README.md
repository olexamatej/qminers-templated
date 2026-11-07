# Zx11 — seven online tail-calibration buckets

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
| ID / round | r2-20261107-220727z-zx11-tail-buckets / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Branch | experiments/r2-20261107-220727z-zx11-tail-buckets |
| Parent | Original HB8; Zx10 saturation rejected in all five folds |
| Baseline | Frozen HB8 e1cfb6f5…c257, fresh compatible remote control |

## 1. Hypothesis

Replace only the scalar take calibration with a signed piecewise estimate after sufficient causal support. Keep fixed original experts/features, raw passive shift, all sizing/risk, and take hurdle0.9. No parameter sweep or composition. Original source “Quantitative Strategy Architecture”/gpt-plan.md was not found in the user-suggested wiki; user explicitly authorized own definitions. The following seven buckets are this experiment's design, not recovered source facts; no missing reading list is invented.

Bounds in prediction ticks: (-inf,-1.5),[-1.5,-.9),[-.9,-.3),[-.3,.3),[.3,.9),[.9,1.5),[1.5,inf). Sample the first valid spread1 callback at least50ms after the preceding sample. Label is last valid market-only mid at t+1s minus mid(t), matured strictly after endpoint to include all same-timestamp rows; no activation offset is claimed for this target. No offline fit, no future initialization. Each bucket starts with an analytic zero-move prior of20 pseudo-observations; this is a conservative fixed prior, not an estimate from Round2. On each matured label increment n and update mean +=clip(label-mean,-4,+4)/(20+n). Retain raw label count/sum/squared-error diagnostics; innovation clipping does not rewrite evaluation labels.

Until n>=30 use the original scalar calibration exactly. Thereafter use ratio=max(0,min(1,sign(pred)*bucket_mean/abs(pred))), zero at pred0. This cannot reverse direction or amplify raw forecast. The existing CAL_RMIN=.3 and take hurdle .9 remain unchanged. Original scalar state keeps updating to supply sparse-bin fallback. Bucket state resets each fold. Counts/means and fallback/active uses are exposed through existing strategy stats, with300s progress snapshots and EOF pending-label counts.

Acceptance: aggregate PnL>=+1%, >=4/5 positive paired deltas, no higher penalty or lower worst fold; drawdown deterioration>5% is risk tradeoff. Mechanism also needs higher net IOC1s VW fill markout with>=20 matured matches/>=1000 lots per batch. Inadequate support means inconclusive. Budget two remote5-fold batches, no variants. The1000lot requirement is sample sufficiency, not statistical independence.

R2 SHA88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4 train[67,3600000000)us, expanding5/.375, fixed original availability67us, embargo0. Fresh accounts/features/online state; prefix reconstructs market/FIFO without strategy callbacks. Public data exposed; T1 not evaluated. No validation/test, active changes or submission.

## 2. What works and how

Proposed PIECEWISE_CAL flag, exact original scalar fallback and original behavior when disabled. Test bin boundaries, warmup/fallback, strict maturity and same-timestamp labels, clipped innovations, sparse-bin behavior, reset/EOF, and disabled native order/trade replay equality. Existing unchanged evaluator observers measure fill markout and final strategy stats; no new evaluator feature or unregistered CLI flag.

## 3. Actual results

**NEPOTVRDENÉ / not run.** Registration prepared on an isolated branch while another agent owns a main merge; must be merged to main before implementation branch and measurement.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07T22:07:27.291118+00:00 | LufyCZ / gpt-6-astra / xhigh | Preregistration | not run |
