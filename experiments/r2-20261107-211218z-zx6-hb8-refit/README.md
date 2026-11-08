# Zx6 — complete Round2 HB8 prefix refit

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6-astra · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T211329365868Z-83eddbb91fa0](../runs/20261107T211329365868Z-83eddbb91fa0/outcome.json) | r2-20261107-211218z-zx6-hb8-refit-Zx6-hb8 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 9324.23 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1864.85 | 248.646 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11353.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T211351117784Z-919837c6ab74](../runs/20261107T211351117784Z-919837c6ab74/outcome.json) | r2-20261107-211218z-zx6-hb8-refit-Zx6-hb5 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 14498.9 | 42910 | 545.13 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2899.77 | 386.637 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16207.0; F2: -27092.0; F3: -10118.13; F4: 13082.0; F5: 22420.0 |
| [20261107T211401761695Z-699841206764](../runs/20261107T211401761695Z-699841206764/outcome.json) | r2-20261107-211218z-zx6-hb8-refit-Zx6-refit | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -2970.78 | 50459.1 | 1306.78 | expanding-walk-forward-v1 / fit=hb8-ols-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -594.156 | -79.2208 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16946.0; F2: -38629.12; F3: -10573.62; F4: 6256.0; F5: 23029.96 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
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

**Archive: preregistered trading criterion failed.** Next parent chosen only after evaluating the criterion; a rejected refit cannot silently become a promoted baseline. Zx7 may compare normalization to this refit as an experimental ablation, with original HB8 retained as control and acceptance still required.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07T21:12:18.488336+00:00 | LufyCZ / gpt-6-astra / xhigh | Preregistration | not run |

### Complete remote results and decision

[All three attempts](remote-runs.json), [refit comparison](compare-refit.json), [HB5 comparison](compare-hb5.json), [remote provenance](remote-provenance.json). All three batches completed, no failure/timeout/retry or sweep.

| Fold | Frozen HB8 PnL | Refit PnL | Paired delta | Fit rows | Sampled prediction MSE fixed / refit | Base/U rank |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 11353.00 | 16946.00 | +5593.00 | 25440 | 9.7455 / 9.0809 | 26/131 |
| 2 | -25763.00 | -38629.12 | -12866.12 | 33922 | 13.3405 / 13.3506 | 26/131 |
| 3 | -8962.77 | -10573.62 | -1610.85 | 42414 | 9.4991 / 9.4804 | 26/131 |
| 4 | 11867.00 | 6256.00 | -5611.00 | 50910 | 8.8608 / 9.5290 | 26/131 |
| 5 | 20830.00 | 23029.96 | +2199.96 | 59398 | 9.0967 / 8.8358 | 26/131 |

Total frozen HB8 PnL 9324.23; refit -2970.78; paired delta -12295.01; positive folds 2/5. Penalty 437.77 → 1306.78; worst fold -25763.00 → -38629.12; max sampled fold drawdown 41813.00 → 50459.12 (+20.68%). HB5 remains the secondary fixed control at 14498.87.

Batch wall times: HB8 20.50s, HB5 9.54s, refit 119.13s, including fit/extraction. Timing breakdown, process RSS, full models/intercepts/blend, actual information intervals and prediction diagnostics are in runner records. No coefficient from score labels enters the fit. Counts/ranks and any sparse fallback are explicit in fit.json.

**Archive.** The mechanism is causal and reproducible but this particular raw-unit recipe does not meet any trading promotion criterion. It does not establish that all possible HB8 refits fail. Original HB8 remains the accepted control. Zx7 must be a separately registered normalized-fit hypothesis against original HB8 plus this rejected raw-fit ablation; none of Zx6's fitted weights are applied to changed units or silently promoted. No alpha activation/submission. T1 not evaluated; public development evidence only.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07T21:17:43.748995+00:00 | LufyCZ / gpt-6-astra / xhigh | Three complete remote five-fold batches | Archive refit; original HB8 control retained |
