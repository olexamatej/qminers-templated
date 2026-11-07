# Zx7 — bounded-preserving flow scale EWMA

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
| ID / round | r2-20261107-211854z-zx7-flow-ewma / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Branch | experiments/r2-20261107-211854z-zx7-flow-ewma |
| Parent | Original frozen HB8; rejected [Zx6](../r2-20261107-211218z-zx6-hb8-refit/README.md) is an ablation control only |
| Baseline | HB8 e1cfb6f5…c257; new same-source fixed and raw-refit controls |

## 1. Hypothesis

Normalizing unbounded flow volume/count inputs on their own causal scale reduces regime-dependent units and improves the complete refit. Preserve all bounded features. Source audit shows signed flow is already tanh bounded, so the exact first intervention is six unbounded log-flow inputs, not an invented claim that all HB8 flow is unbounded. No old weights will be applied to new units. This is a new mechanism on original HB8; Zx6's rejected weights are not inherited/promoted.

Primary criterion against fixed original HB8: total PnL>=+1%, >=4/5 positive paired deltas, aggregate penalty no higher, worst fold no lower. Max sampled drawdown deterioration>5% is risk tradeoff, not promote. Isolated mechanism additionally needs delta>=.01*abs(raw-refit PnL), >=4/5 positive deltas, no penalty/worst-fold deterioration vs raw refit. Absolute scale handles a negative parent PnL without making a loss pass by multiplication. Budget exactly three remote five-fold batches, zero sweep; source changes require new controls.

Dataset R2 SHA88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4 train[67,3600000000)us, expanding5/.375, embargo0 and complete interval containment. Score/reset contract unchanged. All public data explored; T1 not evaluated; no validation/test/submission.

## 2. What works and how

Proposed mechanism behind constructor flag flow_normalize (defaultFalse). Base index15 log1p(1s traded lots), and rich robust group indices6,13,20,27,34 log1p(trade counts over .1/.3/1/3/10s) each use an independent RMS. For current x and elapsed dt seconds, alpha=1-exp(-ln(2)*dt/120), m2 += alpha*(x*x-m2), output=x/max(1,sqrt(m2)). Initialize m2=1 at the first callback, no data-estimated prior; same-timestamp updates have alpha0. Reset each fold. This deterministic unit prior precedes the prefix, and all updates use only available prefix/online observations. All bounded features, price changes, depth inputs and EMA formulas remain unchanged. No centering, no alternative half-life or floor sweep.

New explicit recipe hb8-flow-ewma-v1 shares the verified complete fitting algorithm but validates the transformed feature source and archives its own recipe/params/source identity. Same raw-unit rcond1e-8, target, sampling50ms, U_MIX.5, R/gate/execution settings as Zx6. Whole-prefix information intervals include the new scale history. All six scales are rebuilt causally for training and reset to the same fixed unit prior at each score start; no last-score state crosses folds. Original strategy remains frozen.

Technical gates: disabled flag preserves all features and orders on a controlled tape; enabled flag preserves bounded feature components; half-life/time weighting, zero dt, no future effects, per-instance resets and offline/online parity tested. Existing runner fit tests remain valid. All economic evidence remote via existing experiment.py.

## 3. Actual results

**NEPOTVRDENÉ / not run.** Decision pending. If rejected, later independent work uses original HB8, not the rejected normalization settings. Zx8 robust target must then explicitly use the last supported feature contract rather than silently stack rejected changes.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07T21:18:55.057124+00:00 | LufyCZ / gpt-6-astra / xhigh | Preregistration | not run |
