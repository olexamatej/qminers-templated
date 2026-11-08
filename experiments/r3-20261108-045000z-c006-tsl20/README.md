# r3-20261108-045000z-c006-tsl20

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T043305982005Z-43a1027957a3](../runs/20261108T043305982005Z-43a1027957a3/outcome.json) | r3-20261108-045000z-c006-tsl20-off | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 221018 | 9212 | 665.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44203.5 | 5893.8 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27643.53; F2: 44552.0; F3: 74093.0; F4: 28172.03; F5: 46557.0 |
| [20261108T043305993392Z-367176d2106c](../runs/20261108T043305993392Z-367176d2106c/outcome.json) | r3-20261108-045000z-c006-tsl20-baseline | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 221018 | 9212 | 665.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44203.5 | 5893.8 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27643.53; F2: 44552.0; F3: 74093.0; F4: 28172.03; F5: 46557.0 |
| [20261108T043306000336Z-8ae9fe562410](../runs/20261108T043306000336Z-8ae9fe562410/outcome.json) | r3-20261108-045000z-c006-tsl20-tsl20 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 224503 | 9212 | 515.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44900.5 | 5986.74 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27356.53; F2: 45680.0; F3: 73858.0; F4: 28162.03; F5: 49446.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: LufyCZ / claude-opus-5-5 / high.

## Hypothesis

If C006 shortens its no-take-after-mid-change gate from 100 ms to 20 ms (TSL_MIN_US=20000), walk-forward PnL improves vs C006, replicating the C003 result (+6,019, t 1.36, 4/5 folds) on a second parent with a different forecast; C006 inherits the same R1-era gate, and blocked regular takes 20-100 ms after a change earn +0.20..+0.92 ticks/lot at 1 s on R3 train.

Mechanism: Constructor override of the existing class constant TSL_MIN_US only (no new logic). Replication of r3-20261108-040500z-c003-take-gates tsl20 / r3-20261108-043500z-c003-take-timing. Fixed budget: off, tsl20.

Baseline: [request](../runs/20261108T012151773227Z-f1053e496927/request.json), [outcome](../runs/20261108T012151773227Z-f1053e496927/outcome.json). Frozen strategy SHA-256: `daf1eb821594fc10f7b3f60cc5ff218de4be8df4359ae8acfec5ca8995e4ec55`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

Proposed, not measured. Change one mechanism; control: No overrides (off) reproduces C006 exactly

Keep parent risk/execution settings unless they are the declared hypothesis. Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.

## Results

Measured 2026-11-08 04:33 UTC by LufyCZ / claude-opus-5-5 / high vs C006 run `20261108T012151773227Z-f1053e496927`
(221,018). Screen: [screens/20261108T043331663291Z-b6607373e4c7.md](screens/20261108T043331663291Z-b6607373e4c7.md).

| Variant | Run | Δ PnL | Paired t | Fold deltas | Penalty |
| --- | --- | ---: | ---: | --- | ---: |
| off | 20261108T043305982005Z-43a1027957a3 | 0 | — | control ok | 665 |
| tsl20 | 20261108T043306000336Z-8ae9fe562410 | +3,485 (+1.58%) | +1.06 | −287 / +1128 / −235 / −10 / +2889 | 515 |

Observation: same direction as on C003 (+6,019, t 1.36) but smaller and concentrated; top-3 blocks are 122% of Δ,
and the best block (F5 3390–3419 s, +2,479) is also C003-tsl20's best. calm −544, volatile +4,029.
Interpretation: the replication is weak; a material part of the tsl20 gain on both parents is one 30 s block.

Decision: **pending**, not promoted. C006+tsl20 (224,503) is the highest walk-forward score on the dashboard that is
not explained by the 2617 s jump, but neither parent clears t 2.

Related negative (offline, same session): passive-first execution of C003's actual takes (join the touch queue,
cross after T) fills ~0% and loses 7k–96k per 50–200 ms of delay
([passive_first.py](../../research/oracle_patterns_20261108/passive_first.py)); take execution is not the lever.
