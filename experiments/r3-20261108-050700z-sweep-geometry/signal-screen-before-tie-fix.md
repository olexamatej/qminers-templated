Signal lab · 5 expanding folds (validation [1350, 1800), [1800, 2250), [2250, 2700), [2700, 3150), [3150, 3600) s) · grid 100 ms · entry +5 ms · take quantile 0.95

| Feature | Horizon | IC (mean) | IC t | IC>0 folds | Takes | Edge ticks/lot | Edge t | Hit | Residual IC | ΔR² OOS |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `sweep1000` | 1s | +0.061 | +10.62 | 5/5 | 387 | -0.748 | -1.65 | 45% | -0.070 | +0.00001 |
| `sweep1000` | 5s | +0.021 | +1.53 | 3/5 | 127 | -1.248 | -0.80 | 49% | -0.008 | -0.00192 |
| `sweep100` | 1s | +0.116 | +13.10 | 5/5 | 636 | -1.075 | -3.93 | 37% | -0.045 | -0.01823 |
| `sweep100` | 5s | +0.031 | +1.79 | 3/5 | 276 | -1.944 | -2.68 | 42% | -0.017 | -0.00537 |
| `missing1000` | 1s | +0.157 | +8.61 | 5/5 | 292 | +0.082 | +0.15 | 52% | -0.002 | -0.00000 |
| `missing1000` | 5s | +0.061 | +1.87 | 3/5 | 104 | +0.990 | +0.52 | 51% | +0.005 | -0.00304 |
| `deep_imbalance` | 1s | +0.036 | +1.93 | 4/5 | 396 | +0.669 | +1.62 | 46% | -0.061 | -0.00385 |
| `deep_imbalance` | 5s | -0.028 | -0.97 | 2/5 | 137 | +1.664 | +1.14 | 53% | -0.045 | -0.00030 |

IC = Spearman(feature, mid(t+lat+h) − mid(t+lat)) per validation fold; t across folds. Edge = ticks/lot after crossing the spread at t+lat, threshold and sign fitted on each fold's training data, one take per horizon. Positive edge with |t| ≥ 2 is worth a strategy test; it does not include queue position, inventory limits or our own impact.
