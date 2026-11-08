# r3-20261108-034500z-oracle-momentum-hold

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T034637224818Z-b1f2e331427c](../runs/20261108T034637224818Z-b1f2e331427c/outcome.json) | r3-20261108-034500z-oracle-momentum-hold-topup | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 218469 | 9624 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43693.8 | 5825.84 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 26960.0; F2: 42227.0; F3: 71940.0; F4: 30196.0; F5: 47146.0 |
| [20261108T034637228807Z-fb2f6012b082](../runs/20261108T034637228807Z-fb2f6012b082/outcome.json) | r3-20261108-034500z-oracle-momentum-hold-hold1s | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 205794 | 9548 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 41158.8 | 5487.84 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 28462.0; F2: 41075.0; F3: 64093.0; F4: 29227.0; F5: 42937.0 |
| [20261108T034637236499Z-b4b7924e1674](../runs/20261108T034637236499Z-b4b7924e1674/outcome.json) | r3-20261108-034500z-oracle-momentum-hold-off | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T034637261293Z-0e463b831525](../runs/20261108T034637261293Z-0e463b831525/outcome.json) | r3-20261108-034500z-oracle-momentum-hold-hold2s | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 181466 | 9348 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 36293.2 | 4839.09 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27601.0; F2: 37092.0; F3: 52311.0; F4: 27689.0; F5: 36773.0 |
| [20261108T034655281112Z-31536c32af3c](../runs/20261108T034655281112Z-31536c32af3c/outcome.json) | r3-20261108-034500z-oracle-momentum-hold-th4hold1s | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 214617 | 9548 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 42923.4 | 5723.12 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 29456.0; F2: 41711.0; F3: 66133.0; F4: 30524.0; F5: 46793.0 |
| [20261108T034655671843Z-437b2a88709d](../runs/20261108T034655671843Z-437b2a88709d/outcome.json) | r3-20261108-034500z-oracle-momentum-hold-holdonly1s | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 205794 | 9548 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 41158.8 | 5487.84 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 28462.0; F2: 41075.0; F3: 64093.0; F4: 29227.0; F5: 42937.0 |
| [20261108T035140476885Z-7b7c27792391](../runs/20261108T035140476885Z-7b7c27792391/outcome.json) | r3-20261108-034500z-oracle-momentum-hold-holdonly1s-fixed | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 204432 | 9548 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 40886.4 | 5451.52 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 28646.0; F2: 40056.0; F3: 63824.0; F4: 28569.0; F5: 43337.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: LufyCZ / claude-opus-5-5 / high.

## Hypothesis

If C003 tops up to +-100 in the direction of a clean momentum burst (mid moved >=3 ticks within 100 ms and spread back to 1 tick) and optionally holds that exposure for 1-2 s, walk-forward PnL improves vs C003, because on Round 3 train such bursts continue: round-trip IOC edge +2.2..+3.8 ticks/lot at 1-2 s, positive in all five 720 s blocks; the hindsight oracle earns 63% of its train carry in these jump episodes and 72% of each jump remains after a 2-tick confirmation.

Mechanism: Pattern mined from the hindsight IOC oracle (strategies/round3_hindsight_ioc.py) on the train prefix: oracle big-inventory episodes start 0-10 ms before a 10-90 tick move that unfolds over 100-2000 ms. Causal proxy: clean repricing momentum. On trigger send an IOC at the touch for the gap to +-MAX_POS (worst-case band respected); during MH_HOLD_US suppress forecast takes and passive quotes that reduce the aligned position.

Baseline: [request](../runs/20261108T024125643797Z-8ce57eb2778f/request.json), [outcome](../runs/20261108T024125643797Z-8ce57eb2778f/outcome.json). Frozen strategy SHA-256: `f8857abc3ec6c251e5265c7e742e66bcc6aa2555fc770550c526f5ff9f0f1b8d`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

Proposed, not measured. Change one mechanism; control: MH_TH=0 (default) disables the overlay and must reproduce C003 exactly

Keep parent risk/execution settings unless they are the declared hypothesis. Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.

## Results

Measured 2026-11-08 03:46–03:52 UTC by LufyCZ / claude-opus-5-5 / high. Baseline C003 run
`20261108T024125643797Z-8ce57eb2778f` (217,012 summed over 5 expanding walk-forward folds).
Screens: [first grid](screens/20261108T034711064662Z-f4601839f99d.md),
[hold-only ablation re-run](screens/20261108T035149535033Z-0207d57ea5a0.md).
Pattern-mining evidence: [research/oracle_patterns_20261108](../../research/oracle_patterns_20261108/README.md).

| Variant | Run | Overrides | PnL | Δ | Paired t | Screen |
| --- | --- | --- | ---: | ---: | ---: | --- |
| off | 20261108T034637236499Z-b4b7924e1674 | — | 217,012 | 0 | — | control ok (fold-for-fold) |
| topup | 20261108T034637224818Z-b1f2e331427c | MH_TH=3 | 218,469 | +1,457 (+0.67%) | +1.06 | stop (noise) |
| hold1s | 20261108T034637228807Z-fb2f6012b082 | MH_TH=3, MH_HOLD_US=1e6 | 205,794 | −11,218 | −1.71 | stop |
| hold2s | 20261108T034637261293Z-0e463b831525 | MH_TH=3, MH_HOLD_US=2e6 | 181,466 | −35,546 | **−2.23** | stop (significant loss) |
| th4hold1s | 20261108T034655281112Z-31536c32af3c | MH_TH=4, MH_HOLD_US=1e6 | 214,617 | −2,395 | −0.43 | stop |
| holdonly1s | 20261108T034655671843Z-437b2a88709d | MH_TOPUP="False" | — | — | — | **invalid**: string "False" is truthy, run is identical to hold1s |
| holdonly1s-fixed | 20261108T035140476885Z-7b7c27792391 | MH_TH=3, MH_TOPUP=0, MH_HOLD_US=1e6 | 204,432 | −12,580 | −1.92 | stop |

Observations (`explain` of topup vs baseline): the top-up fired 47 times in the five folds (5,782 lots,
1 s markout +2.89 ticks/lot) but displaced C003's own forecast takes (Δ `_take` 1 s markout −14.5k vs
`_mh` +16.7k); net carry +2.3k, spread −0.9k. Markout-PnL t at 1 s is +1.22.

Interpretation (separate from the numbers): the clean-burst continuation is real offline, but C003 already
trades it. At trigger time its inventory is aligned with the burst in 283 of 375 train triggers, and it earns
+85.6k carry inside the oracle's 68 jump windows (positive in 61). Suppressing its reducing takes/quotes after
a burst (the oracle's "hold through the jump") consistently loses: most bursts are not jumps, and C003's
post-burst reversal takes are profitable (+0.88 ticks/lot vs mid 2 s later on train).

Decision: **archive**. No variant passes the screen; the top-up (+0.67%, t 1.06) stays available behind
`MH_TH` for combination tests but is not promoted. Do not widen the MH_TH/MH_HOLD_US grid.
