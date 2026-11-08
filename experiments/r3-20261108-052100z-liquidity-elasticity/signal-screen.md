Signal lab · 5 expanding folds (validation [1350, 1800), [1800, 2250), [2250, 2700), [2700, 3150), [3150, 3600) s) · grid 100 ms · entry +5 ms · take quantile 0.95

| Feature | Horizon | IC (mean) | IC t | IC>0 folds | Takes | Edge ticks/lot | Edge t | Hit | Residual IC | ΔR² OOS |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `depletion_pred` | 1s | +0.245 | +14.58 | 5/5 | 476 | +1.244 | +6.61 | 62% | -0.084 | -0.00019 |
| `depletion_pred` | 5s | +0.104 | +12.48 | 5/5 | 237 | +1.219 | +1.42 | 58% | -0.004 | -0.00018 |
| `depletion_fv` | 1s | +0.220 | +13.43 | 5/5 | 297 | +1.790 | +5.85 | 62% | -0.120 | -0.00115 |
| `depletion_fv` | 5s | +0.087 | +5.55 | 5/5 | 119 | +3.134 | +2.17 | 59% | +0.020 | -0.00012 |
| `thin_pred` | 1s | +0.239 | +12.35 | 5/5 | 348 | +1.776 | +4.73 | 57% | -0.079 | +0.00025 |
| `thin_pred` | 5s | +0.100 | +11.60 | 5/5 | 119 | +1.008 | +0.58 | 53% | -0.004 | -0.00286 |

IC = Spearman(feature, mid(t+lat+h) − mid(t+lat)) per validation fold; t across folds. Edge = ticks/lot after crossing the spread at t+lat, threshold and sign fitted on each fold's training data, one take per horizon. Positive edge with |t| ≥ 2 is worth a strategy test; it does not include queue position, inventory limits or our own impact.
