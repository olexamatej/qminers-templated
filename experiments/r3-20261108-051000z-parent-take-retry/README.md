# r3-20261108-051000z-parent-take-retry

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T043808191632Z-edd409ee68a4](../runs/20261108T043808191632Z-edd409ee68a4/outcome.json) | r3-20261108-051000z-parent-take-retry-off | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 226293 | 9212 | 515.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 45258.5 | 6034.47 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27623.53; F2: 45471.0; F3: 75372.0; F4: 28562.03; F5: 49264.0 |
| [20261108T043808215277Z-3c0a9c37223e](../runs/20261108T043808215277Z-3c0a9c37223e/outcome.json) | r3-20261108-051000z-parent-take-retry-cool10 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 225635 | 9212 | 515.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 45126.9 | 6016.92 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27278.53; F2: 45301.0; F3: 75337.0; F4: 28562.03; F5: 49156.0 |
| [20261108T043808225618Z-f7f42cbe711e](../runs/20261108T043808225618Z-f7f42cbe711e/outcome.json) | r3-20261108-051000z-parent-take-retry-cool50 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 225906 | 9212 | 515.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 45181.1 | 6024.15 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27572.53; F2: 45416.0; F3: 75199.0; F4: 28562.03; F5: 49156.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: LufyCZ / claude-opus-5-5 / high.

## Hypothesis

If the research parent (C006 + 20 ms gate) shortens its regular take cooldown from 200 ms to 50 ms or 10 ms, walk-forward PnL improves, because on R3 train most cooldown-blocked same-direction signals follow a take that failed to fill (C003 still holds >100 lots of room, n 277 A / 426 B) and still earn +0.42/+0.52 ticks/lot at 1 s from the new touch; with no room _take exits without re-arming, so a shorter cooldown mainly enables retries.

Mechanism: Constructor override of the existing class constant TAKE_COOLDOWN_US (regular state; gated VT_COOL_US 50 ms unchanged). Evidence research/oracle_patterns_20261108/other_gates.py. Fixed budget: off, cool50, cool10.

Baseline: [request](../runs/20261108T043535009620Z-774ef3edce7c/request.json), [outcome](../runs/20261108T043535009620Z-774ef3edce7c/outcome.json). Frozen strategy SHA-256: `e9b6f4a95dc344b1959e252c21cf9e0e2216d506a202a84445338873b14e3c22`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

Proposed, not measured. Change one mechanism; control: No overrides (off) reproduces the research parent run 20261108T043535009620Z-774ef3edce7c exactly

Keep parent risk/execution settings unless they are the declared hypothesis. Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.

## Results

Measured 2026-11-08 04:38 UTC by LufyCZ / claude-opus-5-5 / high vs research parent run
`20261108T043535009620Z-774ef3edce7c` (226,293). Screen: [screens/20261108T043834586674Z-e6611476dc8a.md](screens/20261108T043834586674Z-e6611476dc8a.md).

| Variant | Run | Override | Δ PnL | Paired t | Detectable |
| --- | --- | --- | ---: | ---: | ---: |
| off | 20261108T043808191632Z-edd409ee68a4 | — | 0 | — (control ok) | — |
| cool50 | 20261108T043808225618Z-f7f42cbe711e | TAKE_COOLDOWN_US=50000 | −387 | −0.89 | 866 |
| cool10 | 20261108T043808215277Z-3c0a9c37223e | TAKE_COOLDOWN_US=10000 | −658 | −1.16 | 1,137 |

Offline (research/oracle_patterns_20261108/other_gates.py): the calibration stop never binds on R3 (cal_r >= 0.84);
thin-touch (OPPQ < 30) blocked signals have edge similar to allowed ones but little fillable size; cooldown-blocked
same-direction signals mostly follow a failed take (room > 100) with +0.42/+0.52 ticks/lot at 1 s.

Interpretation: the tiny detectable effect shows the cooldown rarely changes live behavior; failed-take retry states
are short-lived or blocked by the other gates, and the few extra retries are slightly negative. Decision: **archive**.
The remaining R1-era regular-take gates (cooldown, OPPQ, calibration) are not R3 levers; TSL was the only one.
