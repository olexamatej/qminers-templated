# r3-20261108-050700z-sweep-geometry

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

Asymmetric public-book sweep costs predict executable direction beyond top-of-book and parent historical-insert forecasts, improving take selection.

Mechanism: Measure full visible market-side sweep curves at fixed 1000-lot size. Positive ask-minus-bid slippage predicts upward moves when upward liquidity is easier to exhaust; observe actual visible gaps and exclude own orders. Screen residual information before any trading change.

Baseline: [request](../runs/20261108T043535009620Z-774ef3edce7c/request.json), [outcome](../runs/20261108T043535009620Z-774ef3edce7c/outcome.json). Frozen strategy SHA-256: `e9b6f4a95dc344b1959e252c21cf9e0e2216d506a202a84445338873b14e3c22`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

See [the predeclared protocol](PROTOCOL.md). Sweep visible market liquidity from
each touch, excluding own orders. Assign unavailable quantity a 20-tick censoring
cost; it is a liquidity proxy, not an executable price estimate. The simulator's
public view excludes levels at distance >=20 ticks (`visible_views`). No trading
source changed: `strategy.py` and `baseline.py` remain byte-identical to the parent.

Two geometry tests passed (exact sweep arithmetic, censored quantity, symmetric
books, own orders, empty side). The native observer made zero trades. Its 36000
sample timestamps exactly match the independently generated parent observations.
All signal_lab prefix causality checks passed.

## Results

**Decision: archive; no trading variant or promotion.** Corrected five-fold
[signal screen](signal-screen.md), [JSON](signal-screen.json).

| Feature, 1 s | Edge ticks/lot | Edge t | Residual IC | Incremental R² |
| --- | ---: | ---: | ---: | ---: |
| 1000-lot sweep asymmetry (primary) | -0.748 | -1.65 | -0.070 | +0.00001 |
| 100-lot sweep asymmetry | -1.075 | -3.93 | -0.048 | -0.01823 |
| Missing 1000-lot depth asymmetry | +0.082 | +0.15 | +0.008 | approximately zero |
| Depth imbalance beyond the first two ticks | +0.669 | +1.62 | -0.061 | -0.00385 |

The primary feature had positive raw IC in all five folds (+0.061 mean), but
negative executable edge and residual IC. Its five-second edge was also negative,
-1.248 ticks/lot with t=-0.80. Diagnostics do not pass the gate either. There was
no size/depth/threshold sweep and no parameter promotion.

The tie-ranking bug found during this experiment was fixed in `3c73b4396` and
merged in `65ea3594d`; all screens above were rerun. Original
`signal-screen-before-tie-fix.*` outputs are retained as superseded evidence.
The one-second missing-depth raw IC fell from +0.157 to +0.055; its five-second
edge fell from +0.990 to +0.144 because one prefix-trained direction changed.
This demonstrates why a signal screen must not be presented as strategy PnL.
Existing strategy PnLs are unaffected. Older signal-lab IC reports elsewhere
have not been audited or regenerated.

## Parent PnL and important periods

Parent **226292.56**, five train-fold PnLs **27623.53 / 45471 / 75372 / 28562.03 /
49264**. Penalty **515.44**, maximum sampled fold drawdown **9212**. No new strategy
PnL was produced because the information gate failed.

Retrospective 30-second sampled-PnL blocks, from [analysis](analyze_blocks.py) and
[full geometry summaries](blocks.json):

| Period (train seconds) | PnL | Mean sweep asymmetry | Mean parent forecast |
| --- | ---: | ---: | ---: |
| 2610–2640 | -7312 | -0.045 | +0.125 |
| 2730–2760 | -205 | -0.023 | -0.036 |
| 3060–3090 | +192 | +0.009 | +0.002 |
| 2370–2400 | +10554 | +0.328 | +0.108 |
| 2310–2340 | +12048 | +0.023 | +0.031 |
| 2430–2460 | +12485 | -0.266 | -0.066 |

These are the three weakest and strongest blocks. The worst block's negative
sweep asymmetry against a positive parent forecast is suggestive only; the
predeclared screen does not support turning that retrospective observation into
a trading trigger. Block averages can also hide rapid within-block changes.
No validation/test, full-tape replay or submission was performed.
