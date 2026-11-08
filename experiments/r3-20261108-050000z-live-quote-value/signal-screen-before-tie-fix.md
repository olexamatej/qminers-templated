Signal lab · 5 expanding folds (validation [1350, 1800), [1800, 2250), [2250, 2700), [2700, 3150), [3150, 3600) s) · grid 100 ms · entry +5 ms · take quantile 0.95

| Feature | Horizon | IC (mean) | IC t | IC>0 folds | Takes | Edge ticks/lot | Edge t | Hit | Residual IC | ΔR² OOS |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `survivor_center` | 1s | +0.099 | +5.78 | 5/5 | 539 | -0.202 | -0.95 | 45% | -0.082 | -0.00135 |
| `survivor_center` | 5s | +0.033 | +9.96 | 5/5 | 226 | +0.445 | +0.67 | 52% | -0.001 | -0.00040 |
| `survivor_count_imb` | 1s | +0.128 | +16.02 | 5/5 | 644 | +0.268 | +1.31 | 46% | -0.050 | -0.00100 |
| `survivor_count_imb` | 5s | +0.027 | +2.03 | 4/5 | 297 | -1.295 | -1.91 | 43% | -0.021 | -0.00060 |
| `fresh_center` | 1s | +0.120 | +7.28 | 5/5 | 500 | +0.053 | +0.24 | 47% | -0.083 | -0.00139 |
| `fresh_center` | 5s | +0.040 | +7.79 | 5/5 | 218 | +0.606 | +0.91 | 56% | +0.002 | -0.00043 |
| `survivor_minus_fresh` | 1s | -0.140 | -9.96 | 0/5 | 664 | +0.241 | +0.91 | 46% | -0.004 | +0.00045 |
| `survivor_minus_fresh` | 5s | -0.054 | -4.74 | 0/5 | 275 | +0.635 | +0.84 | 52% | -0.021 | -0.00003 |

IC = Spearman(feature, mid(t+lat+h) − mid(t+lat)) per validation fold; t across folds. Edge = ticks/lot after crossing the spread at t+lat, threshold and sign fitted on each fold's training data, one take per horizon. Positive edge with |t| ≥ 2 is worth a strategy test; it does not include queue position, inventory limits or our own impact.
