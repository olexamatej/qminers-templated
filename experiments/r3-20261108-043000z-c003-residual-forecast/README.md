# r3-20261108-043000z-c003-residual-forecast

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T041048889261Z-759734dab1f1](../runs/20261108T041048889261Z-759734dab1f1/outcome.json) | r3-20261108-043000z-c003-residual-forecast-rc05 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 212775 | 9300 | 589.89 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 42555 | 5674 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 25033.53; F2: 39683.71; F3: 73395.0; F4: 26325.87; F5: 48337.0 |
| [20261108T041048894074Z-012c3b5919ca](../runs/20261108T041048894074Z-012c3b5919ca/outcome.json) | r3-20261108-043000z-c003-residual-forecast-regfv | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 203817 | 9624 | 622.14 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 40763.4 | 5435.12 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 24670.86; F2: 38308.0; F3: 70844.0; F4: 25838.0; F5: 44156.0 |
| [20261108T041048900702Z-b3183591f41f](../runs/20261108T041048900702Z-b3183591f41f/outcome.json) | r3-20261108-043000z-c003-residual-forecast-rc1 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 193552 | 9300 | 630.07 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 38710.4 | 5161.39 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 22827.39; F2: 34791.54; F3: 72272.0; F4: 21649.0; F5: 42012.0 |
| [20261108T041048924493Z-3010bf2674d0](../runs/20261108T041048924493Z-3010bf2674d0/outcome.json) | r3-20261108-043000z-c003-residual-forecast-off | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T041107652252Z-51d04985f17d](../runs/20261108T041107652252Z-51d04985f17d/outcome.json) | r3-20261108-043000z-c003-residual-forecast-rc1regfv | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 193420 | 9300 | 507.84 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 38684 | 5157.87 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 23577.0; F2: 35454.16; F3: 71200.0; F4: 22993.0; F5: 40196.0 |
| [20261108T041204464434Z-2280d94d14ba](../runs/20261108T041204464434Z-2280d94d14ba/outcome.json) | r3-20261108-043000z-c003-residual-forecast-rcfair1 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 218241 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43648.2 | 5819.76 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 28454.0; F2: 41112.0; F3: 71031.0; F4: 29634.0; F5: 48010.0 |
| [20261108T041204467757Z-d6f13bc3db4e](../runs/20261108T041204467757Z-d6f13bc3db4e/outcome.json) | r3-20261108-043000z-c003-residual-forecast-off-v2 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T041204489192Z-e24ce5ecb73e](../runs/20261108T041204489192Z-e24ce5ecb73e/outcome.json) | r3-20261108-043000z-c003-residual-forecast-rcfair2 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 216399 | 9624 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43279.8 | 5770.64 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27852.0; F2: 41076.0; F3: 70732.0; F4: 28780.0; F5: 47959.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: LufyCZ / claude-opus-5-5 / high.

## Hypothesis

If C003 adds a prefix-fit residual correction to its R1-fitted forecast (discount 1 s flow, follow 100 ms flow, fade 10 s moves and 20-tick visible-depth imbalance) and/or lets regular-state takes use pred+fv instead of pred, walk-forward PnL improves, because on R3 the correction raises 1 s rank IC in all six windows (F1-F5: .333->.341, .325->.328, .365->.382, .336->.340, .304->.309) and pred+fv beats pred for regular-state samples in 5/6 windows (mean F1-F5 .319->.334).

Mechanism: RC_K*delta added to pred after the HB25 forecast; delta = RC_COEF . (f1s, flow ratio 1s, dm1s, dm10s, dm60s, market-only visible depth imbalance, f100), ridge-fit (alpha 1000, no intercept used) to the 1 s residual after OLS on pred and fv, on [0, 1349 s) only (prefix of the first validation fold). REG_TAKE_FV: regular-state take signal = pred + fv_signal. Evidence: research/oracle_patterns_20261108/residual_screen.py, residual_fit_final.py, fv_weight.py.

Baseline: [request](../runs/20261108T024125643797Z-8ce57eb2778f/request.json), [outcome](../runs/20261108T024125643797Z-8ce57eb2778f/outcome.json). Frozen strategy SHA-256: `f8857abc3ec6c251e5265c7e742e66bcc6aa2555fc770550c526f5ff9f0f1b8d`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

Proposed, not measured. Change one mechanism; control: RC_K=0 and REG_TAKE_FV=0 (defaults) reproduce C003 exactly

Keep parent risk/execution settings unless they are the declared hypothesis. Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.

## Pre-registration note — 2026-11-08 04:14 UTC (before measuring revision 2)

Diagnosis of rc1 (explain vs baseline): carry +32,746 (calm +21,185) but +459 take orders / +80k taker lots
(spread −40,121) and −32k passive lots (spread −15,722). New mechanism, declared before measuring:
RC_SCOPE=1 applies the same correction only to the quote fair value (fair += FAIR_K·delta); takes, pulls and
calibration keep the parent forecast. Fixed budget: two variants, RC_K=1 and RC_K=2 with RC_SCOPE=1, plus off.
Same screen. No further scope/K variants from these runs.

## Results

Measured 2026-11-08 04:10–04:13 UTC by LufyCZ / claude-opus-5-5 / high vs C003 run
`20261108T024125643797Z-8ce57eb2778f` (217,012). Screens:
[revision 1](screens/20261108T041117751665Z-d0f3b003c066.md), [revision 2 (fair-only)](screens/20261108T041221272779Z-40d1da1c5028.md).

| Variant | Run | Overrides | Δ PnL | Paired t | Penalty |
| --- | --- | --- | ---: | ---: | ---: |
| off | 20261108T041048924493Z-3010bf2674d0 | — | 0 | — | 350 (control ok) |
| rc1 | 20261108T041048900702Z-b3183591f41f | RC_K=1 | −23,460 (−10.8%) | **−3.22** | 630 |
| rc05 | 20261108T041048889261Z-759734dab1f1 | RC_K=0.5 | −4,237 | −0.90 | 590 |
| regfv | 20261108T041048894074Z-012c3b5919ca | REG_TAKE_FV=1 | −13,195 (−6.1%) | **−2.50** | 622 |
| rc1regfv | 20261108T041107652252Z-51d04985f17d | RC_K=1, REG_TAKE_FV=1 | −23,592 | −2.72 | 508 |
| rcfair1 | 20261108T041204464434Z-2280d94d14ba | RC_K=1, RC_SCOPE=1 | +1,229 | +0.92 | 350 |
| rcfair2 | 20261108T041204489192Z-e24ce5ecb73e | RC_K=2, RC_SCOPE=1 | −613 | −0.39 | 300 |

Observation (`explain` rc1 vs baseline): Δ = spread capture −55,959 + carry +32,746 (calm +21,185, volatile
+11,560); `_take` +459 orders / +80,049 taker lots (spread −40,121); `_side` −32,313 passive lots (spread −15,722).

Interpretation: the correction carries real directional information (higher rank IC in all six windows, carry
+32.7k), but C003's policy converts forecast variance into extra IOC takes at fixed thresholds and displaces
passive fills; execution cost exceeds the carry gain. Restricted to quote pricing the information is worth
~nothing. Better forecast IC is not the bottleneck; the forecast-to-take mapping is.

Decision: **archive** (rc1/regfv significantly negative; fair-only inside noise). Do not tune RC_K further.
A take rule on calibrated expected edge (label-unit forecast vs cost) is a separate hypothesis.
