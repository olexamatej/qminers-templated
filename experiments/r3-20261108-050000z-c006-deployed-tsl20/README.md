# r3-20261108-050000z-c006-deployed-tsl20

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T043535009620Z-774ef3edce7c](../runs/20261108T043535009620Z-774ef3edce7c/outcome.json) | r3-20261108-050000z-c006-deployed-tsl20-tsl20 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 226293 | 9212 | 515.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 45258.5 | 6034.47 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27623.53; F2: 45471.0; F3: 75372.0; F4: 28562.03; F5: 49264.0 |
| [20261108T043535010956Z-a6baa8cccf7e](../runs/20261108T043535010956Z-a6baa8cccf7e/outcome.json) | r3-20261108-050000z-c006-deployed-tsl20-baseline | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 221018 | 9212 | 665.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44203.5 | 5893.8 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27643.53; F2: 44552.0; F3: 74093.0; F4: 28172.03; F5: 46557.0 |
| [20261108T043535013509Z-ea44e308bc9b](../runs/20261108T043535013509Z-ea44e308bc9b/outcome.json) | r3-20261108-050000z-c006-deployed-tsl20-deployed | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 222702 | 9212 | 665.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44540.3 | 5938.71 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27804.53; F2: 44343.0; F3: 75607.0; F4: 28572.03; F5: 46375.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: LufyCZ / claude-opus-5-5 / high.

## Hypothesis

If the deployed C006 (all-trades flow fix, sha 7a5cbe41) shortens its no-take-after-mid-change gate from 100 ms to 20 ms, walk-forward PnL improves vs the same deployed C006, replicating tsl20 on C003 (+6,019, t 1.36) and pre-fix C006 (+3,485, t 1.06). User-approved candidate for the new research parent.

Mechanism: Source = strategies/hybrid_mm_r3_regime_fv_dmr.py (deployed) with class constant TSL_MIN_US = 20_000 and an optional constructor override. Arm "deployed" (TSL_MIN_US=100000) is exactly the deployed C006 policy; arm "tsl20" is the file default. Decision statistic: paired tsl20 vs deployed. The pre-fix baseline run is only the idea anchor.

Baseline: [request](../runs/20261108T012151773227Z-f1053e496927/request.json), [outcome](../runs/20261108T012151773227Z-f1053e496927/outcome.json). Frozen strategy SHA-256: `daf1eb821594fc10f7b3f60cc5ff218de4be8df4359ae8acfec5ca8995e4ec55`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

Proposed, not measured. Change one mechanism; control: deployed arm (TSL_MIN_US=100000) is the deployed C006 behavior; compare tsl20 against it with experiment.py paired

Keep parent risk/execution settings unless they are the declared hypothesis. Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.

## Results

Measured 2026-11-08 04:35 UTC by LufyCZ / claude-opus-5-5 / high; expanding walk-forward, 5 folds, fit fixed.
Screen vs the pre-fix C006 anchor: [screens/20261108T043601309480Z-02e41b04ca9e.md](screens/20261108T043601309480Z-02e41b04ca9e.md).

| Arm | Run | Overrides | PnL | Penalty | Max fold DD |
| --- | --- | --- | ---: | ---: | ---: |
| pre-fix C006 (anchor) | 20261108T012151773227Z-f1053e496927 | — | 221,018 | 665 | 9,212 |
| deployed C006 | 20261108T043535013509Z-ea44e308bc9b | TSL_MIN_US=100000 | 222,702 | 665 | 9,212 |
| deployed C006 + tsl20 | 20261108T043535009620Z-774ef3edce7c | — (file default 20 ms) | 226,293 | 515 | 9,212 |

Decision statistic (`experiment.py paired` tsl20 vs deployed): **Δ +3,591, t +1.10**, 95% CI [−2,822, +10,004],
detectable ≈ 6,544; fold deltas −181 / +1,128 / −235 / −10 / +2,889; top-3 blocks 118% of Δ (best F5 3390–3419 s
+2,479, also the best block on C003 and pre-fix C006); calm −438, volatile +4,029.

Interpretation: same direction and size on three parent versions (C003 +6,019 t 1.36; pre-fix C006 +3,485 t 1.06;
deployed C006 +3,591 t 1.10), but below the t 2 screen and partly concentrated in one 30 s block.

Decision: **promoted as research parent by explicit user decision** (2026-11-08), not as a submit candidate.
`strategies/hybrid_mm_r3_regime_fv_dmr_tsl20.py` is byte-identical to this experiment's `strategy.py`
(SHA-256 `e9b6f4a95dc344b1959e252c21cf9e0e2216d506a202a84445338873b14e3c22`), registered in `strategies/active.json` as
`r3-regime-fv-dmr-tsl20`. Baseline run for new experiments on this parent: `20261108T043535009620Z-774ef3edce7c`.
No validation/test, full-tape run or submission was performed or authorized.
