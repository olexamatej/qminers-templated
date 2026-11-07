# r2-20261107-210000z-pnl-max — Round 2 PnL maximization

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
| Member / model / effort | LufyCZ / gpt-6.1-sol / high |
| Branch | `experiments/r2-20261107-210000z-pnl-max` |
| Parent | [Volatility-aware HB5](../r2-20261107-202500z-hb5-vol-extension/README.md) |
| Baseline | `strategies/hybrid_mm_hb5_r2vol.py`, main 9213658; byte-identical control remeasured |
| Date | 2026-11-07 20:56 UTC |

## 1. Hypothesis

Tuning the existing R2 volatility-gated maker execution constants increases train expanding-walk-forward PnL by extracting more calm-regime spread and forecast edge. The user explicitly accepts overfitting: select maximum aggregate PnL without a robustness constraint. Success means beating the freshly measured baseline, with penalties included in PnL.

Use Round 2 locked dataset `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, train [67,3600000000) us only. Default five expanding folds, initial fraction 0.375, HB25 OLS refit per prefix. Actual feature/label intervals and purge are recorded in fold fit.json; nominal history 60 s, label +1.005 s, extra embargo 0. Reconstruct market prefix; reset account, quotes and online state per fold. No new validation/test/full-tape replays. The entire public tape has previously been explored; this is development selection, not untouched OOS evidence.

Budget: at most 48 candidate configurations, including baseline, in two adaptive stages. Stage 1 changes fair response, quote edges, take threshold, and gate window/threshold separately; stage 2 combines leading changes. Choose the highest aggregate PnL measured on the identical plan. Do not claim a mathematical global optimum.

## 2. Mechanism

Reuse the standalone HB5-R2VOL implementation without changing feature extraction, order lifecycle or risk accounting. Parameters already exist as class constants: fair gains, quoting edges, takes, volatility window/threshold and position cap. No new dependencies. Forecast remains causal during replay. Only execution constants change. Baseline comparison is the ablation control.

One file, no-argument BaseStrategy subclass, market LIMIT quotes and IOC takes with 5 ms latency; same ±100 penalty-free band, 1000 hard limit and 10000/s penalty. Fit each fold only on its expanding prefix. Freeze final standalone coefficients using the parent's documented all-train fit; those literal coefficients are replaced per fold by the evaluator.

## 3. Results

Not run. Central runner records will retain every attempt, source identity, parameters, metrics and failures. Decision pending. Promotion only on demonstrated PnL improvement; no submission authorized.

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:56 / registration | LufyCZ / gpt-6.1-sol / high | Read parent evidence and register train-only PnL objective | not run |

Initial C001–C030 batch failed before replay: missing worktree dataset cache. No economic metrics. Corrected cache link and baked constants into standalone D001–D030 files (loader passes params to constructors, while parent intentionally has no arguments). Static assertions checked every generated constant. Failed runner records retained.

2026-11-07 21:01 UTC: stage 1 completed 30/30. Baseline 97133 exactly reproduces parent. Best D013 (EDGE2=1) 103573, D003 (FAIR_K=.3/FAIR_K_S2=.1) 101822. Stage 2 premeasurement: 12 fair/edge combinations plus five combinations of those controls with lower spread-1 edges, no pull, short gate and their union; exact constants in stage2-settings.json. Reserve the 48th evaluated artifact for promoted-file parity.
