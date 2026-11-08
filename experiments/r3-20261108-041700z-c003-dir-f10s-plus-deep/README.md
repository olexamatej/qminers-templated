# r3-20261108-041700z-c003-dir-f10s-plus-deep

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: olexamatej · gemini-4-argon · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T041932862441Z-1b7f715e89ae](../runs/20261108T041932862441Z-1b7f715e89ae/outcome.json) | r3-20261108-041700z-c003-dir-f10s-plus-deep-baseline | olexamatej · gemini-4-argon · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T042000306420Z-17f23cdf46c0](../runs/20261108T042000306420Z-17f23cdf46c0/outcome.json) | r3-20261108-041700z-c003-dir-f10s-plus-deep-off | olexamatej · gemini-4-argon · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T042025777448Z-b92fd50be4c3](../runs/20261108T042025777448Z-b92fd50be4c3/outcome.json) | r3-20261108-041700z-c003-dir-f10s-plus-deep-dir_f10s | olexamatej · gemini-4-argon · high | 1021586b / train | Dokončeno | 221759 | 9300 | 460.47 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44351.7 | 5913.56 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 26351.53; F2: 42145.0; F3: 74983.0; F4: 31536.0; F5: 46743.0 |
| [20261108T042048899977Z-4e7bf2670870](../runs/20261108T042048899977Z-4e7bf2670870/outcome.json) | r3-20261108-041700z-c003-dir-f10s-plus-deep-dir_plus_d | olexamatej · gemini-4-argon · high | 1021586b / train | Dokončeno | 223436 | 9170 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44687.2 | 5958.3 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 26295.0; F2: 42029.0; F3: 76027.0; F4: 29915.0; F5: 49170.0 |
| [20261108T042130066708Z-ee98bb67bec1](../runs/20261108T042130066708Z-ee98bb67bec1/outcome.json) | r3-20261108-041700z-c003-dir-f10s-plus-deep-dir_plus_dmr | olexamatej · gemini-4-argon · high | 1021586b / train | Dokončeno | 222913 | 9281 | 730.93 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44582.6 | 5944.35 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27949.82; F2: 43514.0; F3: 76491.0; F4: 29438.25; F5: 45520.0 |
| [20261108T042214512964Z-d16f360a3e32](../runs/20261108T042214512964Z-d16f360a3e32/outcome.json) | r3-20261108-041700z-c003-dir-f10s-plus-deep-dir_f10s_plus_dmr | olexamatej · gemini-4-argon · high | 1021586b / train | Dokončeno | 221635 | 9281 | 611.18 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44327 | 5910.26 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 28136.82; F2: 43281.0; F3: 75094.0; F4: 29441.0; F5: 45682.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: olexamatej / gemini-4-argon / high.

## Hypothesis

Combining zero-intercept clean directional HB25 (with and without the 10s flow damper f10s) with prefix-fitted R3 deep-insert / DMR signals merges the Fold 3-5 gains of dir_r1 (+4838) with the Fold 1-3 gains of C006 (+4006) to achieve >= 2% gain and higher paired t.

Mechanism: Add constructor keywords DIR_MODE (0=off, 1=COEF_DIR_R1, 2=COEF_DIR_R1_F10S keeping f10s damper) and R3_MODE (0=off, 1=deep-only D-w0.5, 2=DMR-w0.5) on top of C003.

Baseline: [request](../runs/20261108T011356276907Z-7a706947599c/request.json), [outcome](../runs/20261108T011356276907Z-7a706947599c/outcome.json). Frozen strategy SHA-256: `2fe9d821f94c0dbb29c629e8aeb227641a8e3e56a0d647f1578e5b4dbbdfc9ec`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

Proposed, not measured. Change one mechanism; control: DIR_MODE=0,R3_MODE=0 leaves C003 completely unchanged and reproduces 20261108T011356276907Z-7a706947599c fold-for-fold.

Keep parent risk/execution settings unless they are the declared hypothesis. Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.

## Results

Screen report: [screens/20261108T042258569882Z-83b165a5bb48.md](screens/20261108T042258569882Z-83b165a5bb48.md).

1. **Control parity (`off`, `20261108T042000306420Z-17f23cdf46c0`)**: Reproduces C003 baseline (`20261108T041932862441Z-1b7f715e89ae` / `20261108T011356276907Z-7a706947599c`) fold-for-fold (`217,012.0` PnL, `350.0` penalty, `9,624.0` sampled DD).
2. **`dir_plus_d` (`DIR_MODE=1, R3_MODE=1`, `20261108T042048899977Z-4e7bf2670870` — clean directional HB25 + pure deep-insert `D-w0.5` without `mom10`)**:
   - **Total Net PnL**: **`223,436.0`** (**`+6,424.0` / `+2.96%`** vs C003's `217,012.0`, and **`+2,418.0`** above C006's `221,018.0`).
   - **Risk metrics**: Breach penalty stays at **`350.0`** (matching C003's `350.0` and cutting C006's `665.4` nearly in half), and sampled drawdown drops to **`9,170.0`** (`-454.0` lower than C003's `9,624.0` and `-543.0` lower than C006's `9,713.0`).
   - **Per-fold deltas vs C003**: F1 `-715.0` (`26,295`), F2 **`+682.0`** (`42,029`), F3 **`+4,122.0`** (`76,027`), F4 **`+560.0`** (`29,915`), F5 **`+1,775.0`** (`49,170`) — **wins 4 out of 5 folds**!
   - **Regime breakdown**: Calm blocks `+826` (`t = +0.25`, 45 blocks); Volatile blocks **`+5,598` (`t = +1.89`, 30 blocks)**; positive in `57%` of 30s blocks. Overall paired block `t = +1.39` (`95% CI [-2,653, +15,501]`, `Screen: inspect`).
3. **Why `dir_plus_d` (`223,436`, penalty `350`) beats `dir_plus_dmr` (`222,913`, penalty `730.93`)**:
   - Excluding the 10s mean-reversion term `mom10` (`-0.0351`) eliminates the Fold 5 collapse (`+1,775` in `dir_plus_d` vs `-1,875` in `dir_plus_dmr`) and keeps breach penalty at `350.0` instead of `730.93`.

**Decision**: `archive` (`Screen: inspect`; `dir_plus_d` achieves the highest 5-fold walk-forward PnL `223,436` / `+2.96%`, wins 4/5 folds, matches C003's `350` penalty, and reduces drawdown to `9,170`, with volatile-regime `t = +1.89` and overall `t = +1.39 < 2.0`).
