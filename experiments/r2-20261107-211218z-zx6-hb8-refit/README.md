# Zx6 — complete Round2 HB8 prefix refit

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
| ID / round | r2-20261107-211218z-zx6-hb8-refit / 2 |
| Member / model / reasoning effort | LufyCZ / gpt-6-astra / xhigh |
| Branch | experiments/r2-20261107-211218z-zx6-hb8-refit |
| Parent | Original frozen HB8; [Zx5 causal recipe](../r2-20261107-210707z-zx5-hb8-fit/README.md) |
| Baseline | strategies/hybrid_mm_hb8.py SHA e1cfb6f564f6d8abc7ae9e4710987ee817d3d8d418a66c27240940924250c257; fixed HB5 secondary control |

## 1. Hypothesis

Refitting only offline weights on permitted Round2 prefixes improves the original HB8, because the historical scale and feature relationships may mismatch this tape. Zx4 tail inflation supports diagnosis, not trading benefit. Criterion locked before measurement: total PnL >=+1%, >=4/5 positive paired deltas, aggregate penalty no higher, worst fold no lower; >5% max sampled drawdown increase is risk tradeoff, not promote. No optional tuning variants. Budget three full remote five-fold batches (HB8 fixed, HB5 fixed, HB8 refit). Same evaluator source/environment; old fixed runs cannot establish compatibility after the fit-module change.

R2 SHA 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4, locked train [67,3600000000)us; 5 expanding folds, initial .375, no split. Exact plan-only boundaries archived. Per-fold account/orders/features/online calibration reset, market book reconstructed from prefix without strategy callbacks. T1 not evaluated. Public tape already economically explored; no untouched-holdout claim, validation/test/submission not opened.

## 2. What works and how

Proposed only: explicit hb8-ols-v1 from Zx5, all original 25+105 inputs, raw-unit least squares rcond1e-8, target demeaned within each prefix; base/U intercepts and spread-specific R vectors stored in each fit artifact, U_MIX .5 and all online/execution settings unchanged. No new normalization/label clipping/sizing. Feature information starts at67us, label ends at t+1005000us (activation at t+5000); Fold.training_mask contains complete intervals, extra embargo0. Sampling50ms, same-timestamp endpoint inclusive, EOF incomplete excluded. Sparse R fallback is explicit and reported. This new recipe is not a reproduction claim for the missing historical training procedure.

Fixed controls use documented historical artifact availability at67us, no coefficient-OOS claim. HB8 fixed/refit both enable verified forecast observer for comparable prediction metrics; HB5 has no HB8 observer. Large training arrays remain disposable content-addressed cache; runner records own fit/source/result/metadata/PnL and compact diagnostics.

## 3. Actual results

**NEPOTVRDENÉ / not run.** Decision pending. Next parent chosen only after evaluating the criterion; a rejected refit cannot silently become a promoted baseline. Zx7 may compare normalization to this refit as an experimental ablation, with original HB8 retained as control and acceptance still required.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07T21:12:18.488336+00:00 | LufyCZ / gpt-6-astra / xhigh | Preregistration | not run |
