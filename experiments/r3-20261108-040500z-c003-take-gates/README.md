# r3-20261108-040500z-c003-take-gates

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T035857220477Z-9df5ce37d5ee](../runs/20261108T035857220477Z-9df5ce37d5ee/outcome.json) | r3-20261108-040500z-c003-take-gates-tsl50 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 220340 | 9624 | 437.73 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44068.1 | 5875.74 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27260.0; F2: 43173.0; F3: 72051.0; F4: 30918.0; F5: 46938.27 |
| [20261108T035857221790Z-a69e7b2160e2](../runs/20261108T035857221790Z-a69e7b2160e2/outcome.json) | r3-20261108-040500z-c003-take-gates-tsl0 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 216437 | 9624 | 200 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43287.4 | 5771.66 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 24573.0; F2: 40547.0; F3: 70918.0; F4: 30064.0; F5: 50335.0 |
| [20261108T035857237286Z-38ca0347303f](../runs/20261108T035857237286Z-38ca0347303f/outcome.json) | r3-20261108-040500z-c003-take-gates-off | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T035857262070Z-d11386efcd4d](../runs/20261108T035857262070Z-d11386efcd4d/outcome.json) | r3-20261108-040500z-c003-take-gates-tsl20 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 223031 | 9624 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44606.2 | 5947.5 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27290.0; F2: 43662.0; F3: 71472.0; F4: 30769.0; F5: 49838.0 |
| [20261108T035914543493Z-06c8a02d8f32](../runs/20261108T035914543493Z-06c8a02d8f32/outcome.json) | r3-20261108-040500z-c003-take-gates-th075 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 212359 | 9624 | 515.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 42471.7 | 5662.9 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 24085.53; F2: 41917.0; F3: 70698.0; F4: 28667.03; F5: 46991.0 |
| [20261108T035914741285Z-3db5ba16df88](../runs/20261108T035914741285Z-3db5ba16df88/outcome.json) | r3-20261108-040500z-c003-take-gates-vghold1s | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 215351 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43070.2 | 5742.7 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 26679.0; F2: 40775.0; F3: 71905.0; F4: 28371.0; F5: 47621.0 |
| [20261108T035915545461Z-9e2bf0f112b3](../runs/20261108T035915545461Z-9e2bf0f112b3/outcome.json) | r3-20261108-040500z-c003-take-gates-vgth13 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 217528 | 9624 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43505.6 | 5800.75 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 25719.0; F2: 41497.0; F3: 71609.0; F4: 30965.0; F5: 47738.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: LufyCZ / claude-opus-5-5 / high.

## Hypothesis

If C003 relaxes its R1-era take gates that were never re-measured on Round 3 (TSL_MIN_US 100 ms no-take-after-mid-change; TAKE_TH 0.85) or keeps its profitable volatile state longer, walk-forward PnL improves, because on R3 train regular takes with forecast >=0.85 placed 20-100 ms after a mid change earn +0.27..+0.51 ticks/lot at 1 s in both [0,1350) and [1350,3600), same as currently allowed takes, and forecast 0.7-0.85 earns +0.17..+0.34.

Mechanism: Constructor overrides of existing class constants only (no new logic): TSL_MIN_US, TAKE_TH, VG_HOLD_US, VG_TH. Evidence: research/oracle_patterns_20261108/marginal_takes.py (C003 forecast recorded per callback, continuous train replay; selection on [0,1350), check on [1350,3600)).

Baseline: [request](../runs/20261108T024125643797Z-8ce57eb2778f/request.json), [outcome](../runs/20261108T024125643797Z-8ce57eb2778f/outcome.json). Frozen strategy SHA-256: `f8857abc3ec6c251e5265c7e742e66bcc6aa2555fc770550c526f5ff9f0f1b8d`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

Proposed, not measured. Change one mechanism; control: No overrides (off) reproduces C003 exactly

Keep parent risk/execution settings unless they are the declared hypothesis. Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.

## Results

Measured 2026-11-08 03:59–04:01 UTC by LufyCZ / claude-opus-5-5 / high against C003 run
`20261108T024125643797Z-8ce57eb2778f` (217,012). Screen: [screens/20261108T035931359593Z-7d3f5ab9c6d0.md](screens/20261108T035931359593Z-7d3f5ab9c6d0.md).
Offline motivation: [marginal_takes.py](../../research/oracle_patterns_20261108/marginal_takes.py),
[fill_buckets.py](../../research/oracle_patterns_20261108/fill_buckets.py).

| Variant | Run | Override | Δ PnL | Paired t | Folds + | Notes |
| --- | --- | --- | ---: | ---: | ---: | --- |
| off | 20261108T035857237286Z-38ca0347303f | — | 0 | — | — | control ok |
| tsl50 | 20261108T035857220477Z-9df5ce37d5ee | TSL_MIN_US=50000 | +3,328 (+1.53%) | +0.97 | 4/5 | penalty 438 > 350 |
| tsl20 | 20261108T035857262070Z-d11386efcd4d | TSL_MIN_US=20000 | **+6,019 (+2.77%)** | +1.36 | 4/5 | inspect; top-3 blocks = 112% of Δ |
| tsl0 | 20261108T035857221790Z-a69e7b2160e2 | TSL_MIN_US=0 | −575 | −0.12 | 2/5 | calm −5,500 (t −2.10), volatile +4,925 (t +1.31) |
| th075 | 20261108T035914543493Z-06c8a02d8f32 | TAKE_TH=0.75 | −4,653 | −1.14 | — | penalty 515 |
| vghold1s | 20261108T035914741285Z-3db5ba16df88 | VG_HOLD_US=1e6 | −1,661 | −1.71 | — | |
| vgth13 | 20261108T035915545461Z-9e2bf0f112b3 | VG_TH=1.3 | +516 | +0.16 | — | |

Observation: the TSL ordering matches the offline bucket edges (forecast >= 0.85 takes 20–100 ms after a mid
change earn like later takes; 0–20 ms mixed). Interpretation: the R1-era 100 ms gate is probably too long on
R3, but the gain is inside train noise and concentrated in three 30 s blocks. tsl0's calm/volatile split
suggests the gate protects calm periods and costs in fast markets; a vol-conditioned gate is a separate
hypothesis that needs its own pre-registration (do not refine on these runs).

Decision: **pending / not promoted.** No variant passes (gain >= 2% and t >= 2). tsl20 is the best
candidate for a matched combination or a fresh-data check; TAKE_TH and gate persistence changes are rejected.
