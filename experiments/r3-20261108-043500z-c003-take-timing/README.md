# r3-20261108-043500z-c003-take-timing

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T041609117880Z-0af1e4378b6b](../runs/20261108T041609117880Z-0af1e4378b6b/outcome.json) | r3-20261108-043500z-c003-take-timing-tsl20v | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 222306 | 9624 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44461.2 | 5928.16 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27290.0; F2: 43129.0; F3: 71296.0; F4: 30753.0; F5: 49838.0 |
| [20261108T041609123463Z-388e3c514477](../runs/20261108T041609123463Z-388e3c514477/outcome.json) | r3-20261108-043500z-c003-take-timing-tsl20 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 223031 | 9624 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44606.2 | 5947.5 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27290.0; F2: 43662.0; F3: 71472.0; F4: 30769.0; F5: 49838.0 |
| [20261108T041609123615Z-df2dc71a1bf1](../runs/20261108T041609123615Z-df2dc71a1bf1/outcome.json) | r3-20261108-043500z-c003-take-timing-tsl20topup | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 222772 | 9624 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44554.4 | 5940.59 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27240.0; F2: 43647.0; F3: 71507.0; F4: 30540.0; F5: 49838.0 |
| [20261108T041609123823Z-1af13e27710b](../runs/20261108T041609123823Z-1af13e27710b/outcome.json) | r3-20261108-043500z-c003-take-timing-off | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: LufyCZ / claude-opus-5-5 / high.

## Hypothesis

If C003 shortens its no-take-after-mid-change gate to 20 ms, drops it entirely while its own 5 s volatility is >= 1.2, and/or adds the clean-burst top-up, walk-forward PnL improves vs C003, because on R3 train blocked regular takes 20-100 ms after a change earn +0.20..+0.92 ticks/lot at 1 s in A and B at vol 0.6-1.2, takes <20 ms earn ~0 except at vol >= 1.2 (+0.31 A / +1.80 B), and the two earlier single mechanisms were positive (tsl20 +6,019 t 1.36; topup +1,457 t 1.06).

Mechanism: Iteration of r3-20261108-040500z-c003-take-gates (tsl20) and r3-20261108-034500z-oracle-momentum-hold (topup). TSL_MIN_US override; TSL_HIVOL: when self.vol >= TSL_HIVOL the gate is TSL_HIVOL_US; MH_TH top-up code copied unchanged. Offline evidence research/oracle_patterns_20261108/tsl_by_vol.py. Fixed budget: off, tsl20 (reproduction), tsl20v, tsl20topup; no further grid from these runs.

Baseline: [request](../runs/20261108T024125643797Z-8ce57eb2778f/request.json), [outcome](../runs/20261108T024125643797Z-8ce57eb2778f/outcome.json). Frozen strategy SHA-256: `f8857abc3ec6c251e5265c7e742e66bcc6aa2555fc770550c526f5ff9f0f1b8d`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

Proposed, not measured. Change one mechanism; control: Defaults (no overrides) reproduce C003 exactly; tsl20 must reproduce run 20261108T035857262070Z-d11386efcd4d

Keep parent risk/execution settings unless they are the declared hypothesis. Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.

## Results

Measured 2026-11-08 04:16 UTC by LufyCZ / claude-opus-5-5 / high vs C003 run `20261108T024125643797Z-8ce57eb2778f`
(217,012). Screen: [screens/20261108T041627446945Z-ab66de8675d6.md](screens/20261108T041627446945Z-ab66de8675d6.md).

| Variant | Run | Overrides | Δ PnL | Paired t | Folds |
| --- | --- | --- | ---: | ---: | --- |
| off | 20261108T041609123823Z-1af13e27710b | — | 0 | — | control ok |
| tsl20 | 20261108T041609123463Z-388e3c514477 | TSL_MIN_US=20000 | +6,019 (+2.77%) | +1.36 | +280/+2315/−433/+1414/+2443; reproduces 20261108T035857262070Z-d11386efcd4d |
| tsl20v | 20261108T041609117880Z-0af1e4378b6b | + TSL_HIVOL=1.2, TSL_HIVOL_US=0 | +5,294 | +1.25 | +280/+1782/−609/+1398/+2443 |
| tsl20topup | 20261108T041609123615Z-df2dc71a1bf1 | + MH_TH=3 | +5,760 | +1.29 | — |

Neither the volatility exception nor the top-up adds to tsl20; the gain sits in the volatile blocks (+5.2k,
t 1.48) and its top-3 30 s blocks are 112% of Δ (1860 s, 2910 s, 3390 s; not the 2617 s jump that explains
the leaderboard's large-ioc-follow placebo and noimp results). A purged K-fold diagnostic for more power is not
valid here: C003's FV coefficients were fit on [0, 1350 s) (runner refuses without model provenance).

Decision: **pending** — tsl20 remains the best C003 change measured on R3 train (4/5 folds, independent of the
2617 s jump) but below t 2; no further TSL variants from these runs.
