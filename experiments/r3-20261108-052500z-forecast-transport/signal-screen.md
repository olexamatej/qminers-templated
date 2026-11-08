Signal lab · 5 expanding folds (validation [1350, 1800), [1800, 2250), [2250, 2700), [2700, 3150), [3150, 3600) s) · grid 100 ms · entry +5 ms · take quantile 0.95

| Feature | Horizon | IC (mean) | IC t | IC>0 folds | Takes | Edge ticks/lot | Edge t | Hit | Residual IC | ΔR² OOS |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `raw` | 1s | +0.252 | +11.59 | 5/5 | 365 | +1.803 | +7.26 | 62% | -0.111 | -0.00070 |
| `raw` | 5s | +0.126 | +7.98 | 5/5 | 140 | +3.371 | +3.36 | 59% | -0.006 | +0.00144 |
| `mirror` | 1s | +0.225 | +12.89 | 5/5 | 301 | +1.721 | +5.50 | 62% | -0.126 | -0.00070 |
| `mirror` | 5s | +0.070 | +5.94 | 5/5 | 113 | +3.509 | +3.05 | 59% | -0.059 | +0.00144 |

IC = Spearman(feature, mid(t+lat+h) − mid(t+lat)) per validation fold; t across folds. Edge = ticks/lot after crossing the spread at t+lat, threshold and sign fitted on each fold's training data, one take per horizon. Positive edge with |t| ≥ 2 is worth a strategy test; it does not include queue position, inventory limits or our own impact.
