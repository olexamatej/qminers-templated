# r3-20261108-041427z-fast-onset-takes

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T041508674444Z-8056dd272310](../runs/20261108T041508674444Z-8056dd272310/outcome.json) | r3-20261108-041427z-fast-onset-takes-w1s20 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 223045 | 9624 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44609 | 5947.87 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 42076.0; F3: 71905.0; F4: 30982.0; F5: 51072.0 |
| [20261108T041508691542Z-7e4418c36ca8](../runs/20261108T041508691542Z-7e4418c36ca8/outcome.json) | r3-20261108-041427z-fast-onset-takes-w1s15 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 228538 | 1299 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 45707.6 | 6094.35 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 24619.0; F2: 42298.0; F3: 80389.0; F4: 31510.0; F5: 49722.0 |
| [20261108T041508702367Z-e7cdcf42fd60](../runs/20261108T041508702367Z-e7cdcf42fd60/outcome.json) | r3-20261108-041427z-fast-onset-takes-w05s20 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 233509 | 1299 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 46701.8 | 6226.91 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27722.0; F2: 42262.0; F3: 80697.0; F4: 32206.0; F5: 50622.0 |
| [20261108T041508734973Z-9859930e637d](../runs/20261108T041508734973Z-9859930e637d/outcome.json) | r3-20261108-041427z-fast-onset-takes-off | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T041524629126Z-32d2c1aa36e8](../runs/20261108T041524629126Z-32d2c1aa36e8/outcome.json) | r3-20261108-041427z-fast-onset-takes-w05s20pull | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 233962 | 1299 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 46792.4 | 6238.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 28375.0; F2: 42247.0; F3: 80697.0; F4: 31988.0; F5: 50655.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: LufyCZ / claude-opus-5-5 / high.

## Hypothesis

If C003 switches only its take rule to the gated parameters (t_pred=HB25+FV>.5, 50 ms cooldown, no mid-change wait, no calibration) while a fast 0.5-1 s event-mid realized vol exceeds a design-prefix threshold, PnL improves vs C003 because the 1 s before C003's 5 s-RV gate onset carries a large take edge (+6.1 ticks/lot at 1 s within 0.5 s of onset, +3.6 at 0.5-1 s; ordinary calm +0.04) that the calm rule mostly leaves unused.

Mechanism: Separate fast realized-vol tracker FO_WIN_US/FO_TH; when not gated and fast vol > FO_TH, takes use the gated thresholds/cooldown/TSL/cal/FV terms; passive quoting unchanged (FO_PULL=1 additionally pulls passive quotes like the gate). Offline evidence: research/fresh_mechanisms_20261108/gate_timing_edge.py, onset_features.py (1 s RV AUC .94/.86 for onset within 1 s).

Baseline: [request](../runs/20261108T014214795881Z-2280d24274f4/request.json), [outcome](../runs/20261108T014214795881Z-2280d24274f4/outcome.json). Frozen strategy SHA-256: `f8857abc3ec6c251e5265c7e742e66bcc6aa2555fc770550c526f5ff9f0f1b8d`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

Proposed, not measured. Change one mechanism; control: FO_TH=0 (off) reproduces C003 exactly; FO_PULL variant separates the take channel from the passive-pull channel.

Keep parent risk/execution settings unless they are the declared hypothesis. Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.

## Results

Measured 2026-11-08 04:15 UTC by LufyCZ / claude-opus-5-5 / high against C003 run
`20261108T014214795881Z-2280d24274f4` (217,012). Screen:
[screens/20261108T041534112703Z-6688a031f811.md](screens/20261108T041534112703Z-6688a031f811.md).
Offline motivation (train, continuous C003 replay state): [gate_timing_edge.py](../../research/fresh_mechanisms_20261108/gate_timing_edge.py),
[onset_features.py](../../research/fresh_mechanisms_20261108/onset_features.py); thresholds set from calm-time
quantiles of the design prefix [0,1350) s only (README there).

| Variant | Run | Overrides | PnL | Δ | Paired t | Fold Δ | DD | Notes |
| --- | --- | --- | ---: | ---: | ---: | --- | ---: | --- |
| off | 20261108T041508734973Z-9859930e637d | — | 217,012 | 0 | — | — | 9624 | control ok (fold for fold) |
| w1s20 | 20261108T041508674444Z-8056dd272310 | FO_TH=2, FO_WIN_US=1e6 | 223,045 | +6,033 (+2.78%) | +1.33 | 0/+729/0/+1627/+3677 | 9624 | inspect |
| w05s20 | 20261108T041508702367Z-e7cdcf42fd60 | FO_TH=2, FO_WIN_US=5e5 | 233,509 | **+16,497 (+7.60%)** | +1.59 | +712/+915/+8792/+2851/+3227 | **1299** | inspect; top-3 blocks 95% of Δ |
| w1s15 | 20261108T041508691542Z-7e4418c36ca8 | FO_TH=1.5, FO_WIN_US=1e6 | 228,538 | +11,526 (+5.31%) | +1.12 | −2391/+951/+8484/+2155/+2327 | 1299 | calm −4,664 (t −2.43) |
| w05s20pull | 20261108T041524629126Z-32d2c1aa36e8 | as w05s20 + FO_PULL=1 | 233,962 | +16,950 (+7.81%) | +1.63 | +1365/+900/+8792/+2633/+3260 | 1299 | inspect; top-3 blocks 93% of Δ |

Observations (`explain` w05s20 vs baseline): +39 take orders, +6,117 taker lots; Δ `_take` markout-PnL +10.4k at
0.1 s, +8.7k at 1 s, +7.7k at 5 s; Δ `_side` −1.9k lots. Δ PnL = spread −3.9k, carry +20.3k (volatile +17.2k).
Markout-PnL t: 0.1 s +0.95, 1 s +0.87, 5 s +1.73. Best blocks: F3 [2610,2640) s +8,992 (the −94.5-tick second at
2618 s; C003's worst drawdown), F5 [3390,3420) s +4,488 (+38.5 ticks at 3408 s). Without the three largest blocks Δ is +797.
Sampled DD falls 9624 → 1299 in every variant except w1s20.

Interpretation (separate from the numbers): the mechanism acts where claimed: extra takes in the pre-onset window
with positive markouts at every horizon, 5/5 folds positive for both 0.5 s variants. Pulling passive quotes as well adds
almost nothing (+453), so the value is in the take channel. The gain is essentially two large jumps entered earlier,
so train PnL cannot resolve it (detectable ≈ 20.8k). The lower threshold (1.5) starts to cost in calm periods (t −2.43),
so the detector's false-positive cost is real.

Decision: **pending / not promoted.** No variant passes t ≥ 2. Do not widen the FO_TH/FO_WIN_US grid on these
runs. w05s20 (`FO_TH=2.0, FO_WIN_US=500000`) is the variant to carry into a matched combination with the parent's
forecast work or to a fresh-data check. Its DD reduction (9624 → 1299) is a risk argument independent of PnL.
