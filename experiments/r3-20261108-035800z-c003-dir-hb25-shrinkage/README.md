# r3-20261108-035800z-c003-dir-hb25-shrinkage

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: olexamatej · gemini-4-argon · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T035953446470Z-e66f629a41f7](../runs/20261108T035953446470Z-e66f629a41f7/outcome.json) | r3-20261108-035800z-c003-dir-hb25-shrinkage-baseline | olexamatej · gemini-4-argon · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T040011492239Z-8faff67e36ee](../runs/20261108T040011492239Z-8faff67e36ee/outcome.json) | r3-20261108-035800z-c003-dir-hb25-shrinkage-off | olexamatej · gemini-4-argon · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T040029506100Z-899d3136be15](../runs/20261108T040029506100Z-899d3136be15/outcome.json) | r3-20261108-035800z-c003-dir-hb25-shrinkage-dir_r1 | olexamatej · gemini-4-argon · high | 1021586b / train | Dokončeno | 221850 | 9300 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44370 | 5916 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 26911.0; F2: 40503.0; F3: 76039.0; F4: 30259.0; F5: 48138.0 |
| [20261108T040049821275Z-a7a11964c924](../runs/20261108T040049821275Z-a7a11964c924/outcome.json) | r3-20261108-035800z-c003-dir-hb25-shrinkage-blend35 | olexamatej · gemini-4-argon · high | 1021586b / train | Dokončeno | 217862 | 9078 | 604.51 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43572.5 | 5809.67 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 29861.53; F2: 38715.71; F3: 72663.0; F4: 29623.25; F5: 46999.0 |
| [20261108T040113131888Z-afd6220ca5e9](../runs/20261108T040113131888Z-afd6220ca5e9/outcome.json) | r3-20261108-035800z-c003-dir-hb25-shrinkage-blend50 | olexamatej · gemini-4-argon · high | 1021586b / train | Dokončeno | 218577 | 9078 | 430.22 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43715.4 | 5828.72 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 29787.53; F2: 40095.0; F3: 72278.0; F4: 29806.25; F5: 46610.0 |
| [20261108T040137752133Z-12bc7ea78f70](../runs/20261108T040137752133Z-12bc7ea78f70/outcome.json) | r3-20261108-035800z-c003-dir-hb25-shrinkage-blend50_fast | olexamatej · gemini-4-argon · high | 1021586b / train | Dokončeno | 219238 | 9078 | 450.65 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43847.7 | 5846.36 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 30463.53; F2: 41183.0; F3: 71581.0; F4: 29418.25; F5: 46592.57 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: olexamatej / gemini-4-argon / high.

## Hypothesis

Removing non-directional level drift biases (INTERCEPT, v1s, tsl, sp2, asymmetric lbq/laq, slow lags f10s/dm10/dm60) from C003's Round-1 HB25 forecast and shrinking it toward a variance-matched Round-3 prefix ([60, 1350) s) directional ridge fit improves 1s OOS correlation (0.2683 -> 0.3055) and increases 5-fold walk-forward net PnL by >= 2% with paired t >= 2.

Mechanism: Add constructor keywords DIR_MODE (0=off, 1=clean directional R1 COEF with INTERCEPT=0, 2=35% prefix directional shrinkage, 3=50% prefix directional shrinkage) and FV_FAST_NONLADDER (False=off, True=immediate _fv_insert for non-ladder dist<2 or dist>7 orders). Prefix weights are fitted strictly on [60, 1349) s (before Fold 1 at 1350 s) and variance-matched to C003's prefix HB25 std (0.5383).

Baseline: [request](../runs/20261108T011356276907Z-7a706947599c/request.json), [outcome](../runs/20261108T011356276907Z-7a706947599c/outcome.json). Frozen strategy SHA-256: `2fe9d821f94c0dbb29c629e8aeb227641a8e3e56a0d647f1578e5b4dbbdfc9ec`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

Proposed, not measured. Change one mechanism; control: DIR_MODE=0,FV_FAST_NONLADDER=False keeps C003's exact COEF, INTERCEPT, and _fv_update queue, reproducing baseline 20261108T011356276907Z-7a706947599c byte-for-byte.

Keep parent risk/execution settings unless they are the declared hypothesis. Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.

## Results

Screen report: [screens/20261108T040201778544Z-dc04d1764287.md](screens/20261108T040201778544Z-dc04d1764287.md).

1. **Control parity (`off`, `20261108T040011492239Z-8faff67e36ee`)**: Reproduces the C003 baseline (`20261108T035953446470Z-e66f629a41f7` / `20261108T011356276907Z-7a706947599c`) fold-for-fold (`217,012.0` PnL, `350.0` penalty, `9,624.0` sampled DD).
2. **Zero-parameter clean directional R1 forecast (`dir_r1`, `DIR_MODE=1`, `20261108T040029506100Z-899d3136be15`)**:
   - **Total Net PnL**: **`221,850.0`** (`+4,838.0` / **`+2.23%`** vs C003's `217,012.0`, and `+832.0` above C006's `221,018.0`).
   - **Risk metrics**: Breach penalty drops from `350.0` to **`300.0`** (`-50.0`), and sampled drawdown drops from `9,624.0` to **`9,300.0`** (`-324.0`), passing both risk budgets (`Screen: inspect`).
   - **Per-fold deltas**: F1 `-99.0`, F2 `-844.0`, F3 **`+4,134.0`**, F4 **`+904.0`**, F5 **`+743.0`**. Positive in both calm (`+2,145`, `t = +0.90`) and volatile (`+2,693`, `t = +1.21`) 30s blocks; removing the 3 largest blocks still leaves `+4,022`.
   - **Paired block statistic**: `t = +1.45` (`95% CI [-1,692, +11,368]`, detectable delta `6,663`). Because `t = 1.45 < 2.0`, the gain is inside the 5-fold train noise floor (`detectable ≈ 6,663`).
   - **Mechanism decomposition (`explain`)**: Removing the non-directional level biases (`INTERCEPT`, `v1s`, `tsl`, `sp2`, `qi_f1s`, `f10s`, `dm10`, `dm60`, asymmetric `lbq/laq`) increases inventory carry by `+7,912` (`+4,368` calm, `+3,544` volatile) and reduces penalty by `+50`, while removing the negative `f10s` damper increases IOC take volume by `+6,904` lots (`-3,255` spread capture).
3. **Prefix-fitted directional shrinkage (`blend35` `+850`, `blend50` `+1,565`, `blend50_fast` `+2,226`)**: Fitting HB25 directional weights on `y1` alone (without orthogonalizing against `fv_signal`) double-counts the short-horizon momentum already present in `fv_signal`, helping Fold 1 (`+2,852` to `+3,454`) and Fold 4 (`+63` to `+451`) but hurting Fold 2 and Fold 5 and increasing breach penalty (`430`–`605` vs `350`).

**Decision**: `archive` (keep `dir_r1` recorded as an `inspect` reference that beats C003 by `+4,838` / `+2.23%` with lower penalty `300` and lower drawdown `9,300` and zero Round-3 fitted parameters, but does not cross the `paired t >= 2.0` promotion gate).
