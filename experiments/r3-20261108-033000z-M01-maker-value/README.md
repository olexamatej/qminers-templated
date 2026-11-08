# M01 — opening maker action value (predictive gate)

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: olexamatej / gpt-6.1-sol / high (session detected; dataset log records attribution).

## Claim and preregistration

Compare opening maker Improve, Touch, Wait by expected filled value, not midpoint prediction alone. Parent is corrected C003, source hash `8ae044a248c234fe0a7e2387b808294792155e4666adfe61f3d1cfd0b5584d8a`. Original parent run: `20261108T032151840118Z-b932d9b73848`.
[Protocol fixed before measurement](PROTOCOL.md), [registered hypothesis](../hypotheses/r3-20261108-033000z-M01-maker-value/r1.json).

M00 denotes unchanged parent; M01 is the fitted action-value model; M02 reverses M01's Improve/Touch preferences while preserving its Wait decisions. This experiment first implements the dataset and model gate. `strategy.py` is the untouched parent scaffold, **not** an integrated selector. No strategy was promoted.

## Mechanics and measured scope

Market-only native replay of Round 3 **train only**, ending before 3600 s. Parent forecast/FV input computation is retained; private account path, actual parent IOC trades and existing parent quotes are absent during this signal screen. Flat inventory means sampled quotes are new opening positions. Opportunities are parent at-touch/improved maker recommendations at spread >=2, at most one per side per 100ms. Thus this is neither all market states nor the distribution of an inventory-constrained full policy. Historical parent literals are available by first OOS boundary (1350 s); no forecast fitting uses subsequent folds. Secondary-model train features use the fixed forecast, not a claim of independently cross-fitted stacking.

Each opportunity simulates two separate 100-lot orders, activation +5ms, 250ms active life, cancel +5ms. Value=sum(lots * side * (midpoint at/before decision+1s - actual fill price)); no fill=0. Maker FIFO and partial fills are included; activation can cross after a price move and uses the opposite resting fill prices. Midpoint reference is market-only. Neither spread nor entry cost is deducted again. This is a label proxy, **not strategy PnL**, executable liquidation, or an account return. Overlapping opportunities are not additive account capacity.

Raw CSV event intent is used only for label simulation, including originally unexecuted IOC orders; the six model inputs are public. Queue ahead is tracked by order ID with cancels and better-price arrivals. Same-price post-activation arrivals remain behind. The original post-event visible market path supplies residual new arrivals; shadow quotes do not feed back into that path. Depth beyond 20 ticks is censored. This residual/path approximation can differ from an impacted replay and is explicitly not an exact counterfactual exchange. A native synthetic replay independently confirms fills and timestamps for Touch/Improve, zero-execution IOC, 5ms activation, partial fills and cancel-flight cases.

Six inputs: signed original forecast, signed FV, spread, log queue-ahead, log touch volume, tanh signed 1s flow. Queue-ahead and touch volume coincide for a fresh quote in this flat/no-own-order screen, so those two inputs are collinear; ridge handles it, but this dataset does not identify an independent queue-priority effect. One fixed standardized ridge (lambda=32), targets Touch and Improve−Touch, with Wait value 0. No grid, no clipping of labels, no threshold tuning.

## Dataset and causal evaluation

5584 paired opportunities; 5559 complete rows; 23 censored invalid/depth cases; 2 immature EOF rows excluded. Touch fills in 329 rows, Improve in 3564; all unfilled action labels remain zero. [Dataset metadata and checksums](dataset.json), [compressed dataset](dataset.npz).

Five expanding train folds, initial fraction .375: [1350,1800) ... [3150,3600). Fit strictly on rows with decision+1s < fold start. OOS labels also end before the scored fold boundary. 3397 scored OOS rows. All prefix means/scales and coefficients are saved in [screen.json](screen.json) and `models/M01-fold*.json`; [OOS predictions](oos.npz) include M01, M02 and prefix-selected constant comparisons. No validation/test access or submission.

## Results

**Decision: archive M01 at the predictive gate. Do not integrate into `_side()` or run the economic suite.** The preregistered positive gate failed. No model/threshold expansion follows these results.

| Fold | Prefix rows | OOS rows | M01 proxy value | Prefix constant | M02 reverse |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 2157 | 879 | +1051.5 | +0.0 | -2256.0 |
| 2 | 3037 | 703 | -3068.0 | +0.0 | -3495.0 |
| 3 | 3741 | 373 | +841.0 | +0.0 | +695.5 |
| 4 | 4117 | 827 | -2584.0 | +0.0 | +846.0 |
| 5 | 4944 | 615 | -1510.0 | +0.0 | +1571.5 |

Best constant selected on each prefix was **Wait** in all five folds. M01 total proxy value **-5269.5 tick-lots**, versus Wait 0; positive in only **2/5 folds**. Conservative paired block **t=-1.577**, 95% CI [-11820.3, +1281.3], max SE across 30/60/150s blocks. Removing the three largest absolute blocks still leaves **-2765.0**. This is not a failure attributable solely to one jump.

M01−M02 **-2631.5**, t=-0.576; model preference does not beat its reversed action control. Difference-target OOS MSE **364117.59**, versus prefix-mean **363619.95** (worse). No positive incremental action-value evidence under this fixed feature/model/label recipe. This does not establish that every action-value model is useless.

The planned economic criterion remains >=2% PnL, paired t>=2, >=3/5 wins, penalties and maximum sampled fold drawdown <=parent, with concentration checks. It was **not tested** because its predictive prerequisite failed. No PnL, penalty or drawdown claim is made for a live selector. Closing/opening split and `_side()` integration are deliberately unimplemented behind that gate; parent closing orders, IOC policy and queues are untouched.

## Validation and reproduction

Nine tests pass: FIFO/queue/cancel/partial/IOC/activation cases; independent native fill parity; saved models reconstructed from matured prefixes; paired blocks include zero-opportunity intervals and reset at folds. `catalog --check` verifies generated views.

```sh
.venv/bin/python experiments/r3-20261108-033000z-M01-maker-value/dataset.py
.venv/bin/python experiments/r3-20261108-033000z-M01-maker-value/screen.py
.venv/bin/python -m unittest discover -s experiments/r3-20261108-033000z-M01-maker-value -p 'test_*.py'
```

All code, model weights, zero outcomes and failed hypothesis evidence are retained. Any future change in horizon, features, shadow implementation or model is a new preregistered hypothesis, not continuation of this grid.
