# r2-20261107-200000z-hb8-execution — A — dynamic IOC sizing

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: olexamatej · gpt-6.1-sol · medium.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T194720184543Z-8e01a5afc85d](../runs/20261107T194720184543Z-8e01a5afc85d/request.json) | r2-20261107-200000z-hb8-execution-hb8 | olexamatej · gpt-6.1-sol · medium | 88ff641e / train / walk-forward | Nedokončeno | — | — | — |
| [20261107T194810714728Z-110eb5c11592](../runs/20261107T194810714728Z-110eb5c11592/request.json) | r2-20261107-200000z-hb8-execution-cap50 | olexamatej · gpt-6.1-sol · medium | 88ff641e / train / walk-forward | Nedokončeno | — | — | — |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Member / model / reasoning effort: olexamatej / gpt-6.1-sol / medium (session attribution).
Branch: `experiments/r2-20261107-200000z-hb8-execution`.

## 1. Hypothesis before measurement

Discrete edge, inventory or touch-liquidity sizing can improve take efficiency without losing total maker PnL.

Test the cancel-race reservation alone, then 50/100/200 fixed caps and edge/inventory/liquidity sizing against the identical safe execution control.

Success: >=1% aggregate PnL, >=4/5 paired fold wins, no higher penalties, <=900s / 2GB. Negative/inconclusive variants retained. Isolate each mechanism; combine only strongest non-conflicting winners.

Parent: [HB8 import](../../research/hb8_import_20261107/README.cs.md), [prior execution](../r1-20261107-161000z-hb-execution/README.md), user-owned `gpt-plan.md` (read, not modified). Baseline frozen HB8 `e1cfb6f564f6d8abc7ae9e4710987ee817d3d8d418a66c27240940924250c257`. No newer teammate winner available at registration. No forecast refits, calibration changes, or volatility-normalized gates.

Round 2 dataset `88ff641e...`: train only [67,3600000000) us. Five expanding folds, initial fraction .375, fixed original HB8 forecasts available before Round 2 (model-available-us=1); no refitting or coefficient OOS claim. Online expert/calibration state resets each fold; book reconstructed from prefix without strategy callbacks; feature warm-up inside scoring. Matured online 1s labels only. Extra embargo 0: no offline fit. Validation/test closed to this batch; historically exposed per briefing. No unseen improvement claim.

## 2. Proposed mechanism and controls

Shared experimental standalone code in [execution/strategy.py](../r2-20261107-200000z-hb8-execution/strategy.py). Matching/FIFO, 5ms actions, hard risk 1000, band +/-100 and 10000/s penalties, terminal opposite-market sweep remain engine-owned. IOC gates and threshold unchanged in A-D. Reserve same-side in-flight capacity through cancel confirmation; isolate this from sizing. Original HB8 remains immutable. Diagnostics use causal public/private state; future marks mature only for reporting, never enter decisions.

Predeclared finalists: best qualifying variant and HB8 conservative fallback; if nothing qualifies, return HB8 and explicitly reject complexity. Compare original/safe controls, then test finalists on historical older independent tape and prediction x1.3/x1.6, 10ms latency, 2x chronological event flow. These are robustness diagnostics, never additional optimization data.

## 3. Actual results

Not run. Ranked metrics, fold values, parameter/source/config hashes, fill attribution, inventory, terminal sweep cost and runtime will be linked after execution. Passive/take cash-plus-common-terminal-mark attribution is additive but not standalone counterfactual PnL; 1s markouts are separate diagnostics. EOF unmatched markouts will be counted and excluded.
