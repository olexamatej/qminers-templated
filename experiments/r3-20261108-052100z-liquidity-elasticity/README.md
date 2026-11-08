# r3-20261108-052100z-liquidity-elasticity

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: LufyCZ / gpt-6-astra / xhigh.

## Hypothesis

Recent visible-depth depletion changes the economic scale of the existing forecast; a depth-conditioned forecast carries positive incremental executable information beyond parent signals and volatility.

Mechanism: Primary signal multiplies parent_pred by twice lagged one-second total visible market depth divided by current-plus-lagged depth. This preserves direction and increases magnitude during depletion, reduces it during replenishment. Test against parent_pred, parent_fv, parent_r3 and parent_pred times causal five-second realized volatility before changing trades.

Baseline: [request](../runs/20261108T043535009620Z-774ef3edce7c/request.json), [outcome](../runs/20261108T043535009620Z-774ef3edce7c/outcome.json). Frozen strategy SHA-256: `e9b6f4a95dc344b1959e252c21cf9e0e2216d506a202a84445338873b14e3c22`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

See [the fixed protocol](PROTOCOL.md), [feature definitions](features.py) and
[test](test_features.py). Public visible depth only; no orderbook side is used as
a new direction signal. Primary multiplier stays in [0,2] and preserves parent
forecast direction. Its one-second history is causal and invalid/discontinuous
book segments are missing. The focused test and signal_lab prefix checks pass.

## Results

**Decision: archive; no trading variant or promotion.**
[Corrected signal screen](signal-screen.md), [JSON](signal-screen.json).

| Feature, 1 s | Edge ticks/lot | Edge t | Residual IC | Incremental R² |
| --- | ---: | ---: | ---: | ---: |
| Depletion × parent forecast (primary) | +1.244 | +6.61 | -0.084 | -0.00019 |
| Depletion × FV | +1.790 | +5.85 | -0.120 | -0.00115 |
| Thinness × parent forecast | +1.776 | +4.73 | -0.079 | +0.00025 |

The primary raw IC is +0.245, positive in 5/5 folds. Its positive standalone edge
comes with the parent's established direction; after controlling for parent_pred,
parent_fv, parent_r3 and parent_pred × five-second volatility, the required
incremental gate fails. At five seconds its edge is +1.219 with t=1.42 and residual
IC -0.004. The diagnostic FV interaction's five-second positive edge does not
authorize changing the predeclared primary horizon or feature.

No new PnL was measured. Parent remains 226292.56, native five-fold Round 3 train.
No depletion-window, scale or threshold search followed. No validation/test or
submission. The result rejects this multiplier, not all possible nonlinear uses
of book state. The source strategy is unchanged from the parent.
