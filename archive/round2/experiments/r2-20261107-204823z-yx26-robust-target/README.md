# Yx26 — robust-target — nepotvrdené

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Stav práce přebíráme z [evidence kampaně](../../research/yx_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | Čeká |
| Měření | Čeká |
| Vyhodnocení | Čeká |
| Začlenění | Čeká |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-204823z-yx26-robust-target / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Created | 2026-11-07T20:48:23.639021+00:00 |
| Branch | experiments/r2-20261107-204823z-yx2-measurement-contract (shared first-tranche implementation; each family keeps its own immutable identity) |
| Parent / scope | [Campaign contract](../../research/yx_20261107/README.md); HB5/HB8 are controls, independent probe where stated |

## 1. Hypothesis

Robust or factorized targets improve trading over raw OLS because heavy tails change parameter estimation and conditional uncertainty.

>=1% PnL improvement against abs(OLS parent PnL),>=4/5 positive paired deltas,no higher penalty,no worse worst fold;>5% drawdown deterioration explicit tradeoff. Report historical strict/CAL-off,HB5,HB8,HB5-R2ref separately. One negative point does not reject the whole family; tail sparsity is inconclusive.

## 2. Mechanism and declared design

Huber(epsilon1.35),separate sign+magnitude,heteroscedastic weighted mean x regularization {.1,1}:6 new candidates; OLS and Ridge{.1,1} are controls. Huber alpha is penalty; sign head logistic C=REG, magnitude Ridge log1p(abs(move)) with prefix smearing, expected sign*expected magnitude is an explicit factorization approximation. Heteroscedastic: Ridge mean,residual log-squared Ridge scale,floored/clipped variance[.25,100],weighted Ridge mean; all within prefix, no outer fit. Zx8 current winsorized full-HB8 target is a different mechanism/carrier; no duplicate winsor fit. Yx10/11/12 supply other distinct distribution variants without rerunning them.

Independent strict HB5 economic probe. Original historical HB25 forecast still prices passive quotes; only take signal changes. OVERSUB=False,TAKE_OVERSUB=False,TAKE_CANCEL=True, constant take cap200, freshness100ms,cooldown200ms,spread1,touch depth>=30. Existing online tail calibration disabled for ALL model candidates and their historical control, because it is keyed to the historical prediction. Ordinary I-CAL evidence is related but from another carrier; no claim that disabling calibration is newly discovered. Take threshold .85 ticks and all remaining action mapping fixed. Economic parent for fitted policies is OLS take model; historical strict/CAL-off plus frozen original HB5/HB8/HB5-R2ref are controls. No automatic transfer/promotion from this probe.

Explicit yx-model-v1 uses existing HB25 market-only extraction, first observation in each absolute50ms time bin, complete Fold.training_mask plus label availability. Raw signed mid(t+1.005s)-mid(t+.005s), no target demeaning;>=60s feature history including stale anchors, extra embargo0. Prefix mean/std scaling(floor1e-6), exported into25 raw-unit coefficients/intercept with numeric export parity. Minimum200 eligible rows, otherwise fail. Fixed quoting model availability67us documented. Each fold resets account/orders/online feature state, market FIFO reconstructed from original prefix without trading. Same5 expanding folds/.375 within R2 train[67,3600000000)us; no validation/test/full tape. Development grid selection is exposed public tuning, not independent hyperparameter evidence. Models and inner solver diagnostics stored per fold; deployment needs only arrays/scalars.900s/candidate, numerical libraries and HiGHS1thread,4candidate x5fold workers. Quantile same-timestamp and EOF handling follows shared target contract.

Compact SignalObserver captures output every>=50ms, matures same-timestamp-inclusive labels strictly after endpoint, excludes and counts EOF immature labels. Reports corr/direction/MSE/calibration/tail counts; logistic/table Brier/log-loss, quantile pinball/coverage/width. These are signal-label outcomes, not counterfactual fill rewards or net fill markout. Original HB8 forecast observer is unchanged. Mechanical tests include future perturbation, full five-fold fit, scalar export parity, observer action/PnL parity and probability direction guards.

Main candidate budget:6; all controls counted separately. [Frozen design](../../research/yx_20261107/tranche3-plan.json).

## 3. Actual results

Not run.

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-07T21:34:23.764379+00:00 / preregistration | LufyCZ / gpt-6-astra / xhigh | Freeze model grid | not run |

Premeasurement addendum:8 controls (one extra historical model observer-off control),35 main candidates. Shared ExecutionObserver now supplies1s net fill markouts by LIMIT/IOC submission type; no second spread deduction, EOF incomplete counted. No exact maker/taker classification. Feature/account state has zero warm-up at each score reset. If OLS aggregate is zero, use positive absolute gain and unchanged paired/risk rules.
