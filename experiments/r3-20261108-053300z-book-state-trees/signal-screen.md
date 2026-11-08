Signal lab · 5 expanding folds (validation [1350, 1800), [1800, 2250), [2250, 2700), [2700, 3150), [3150, 3600) s) · grid 100 ms · entry +5 ms · take quantile 0.95

| Feature | Horizon | IC (mean) | IC t | IC>0 folds | Takes | Edge ticks/lot | Edge t | Hit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `parent` | 1s | +0.252 | +12.24 | 5/5 | 306 | +1.964 | +6.49 | 64% |
| `parent` | 5s | +0.104 | +8.11 | 5/5 | 116 | +4.513 | +3.83 | 63% |
| `full` | 1s | +0.244 | +13.28 | 5/5 | 309 | +2.036 | +7.15 | 63% |
| `full` | 5s | +0.096 | +8.66 | 5/5 | 115 | +2.991 | +2.74 | 60% |
| `state_only` | 1s | +0.232 | +12.18 | 5/5 | 318 | +1.964 | +7.00 | 64% |
| `state_only` | 5s | +0.078 | +4.42 | 5/5 | 113 | +4.088 | +3.80 | 59% |

IC = Spearman(feature, mid(t+lat+h) − mid(t+lat)) per validation fold; t across folds. Edge = ticks/lot after crossing the spread at t+lat, threshold and sign fitted on each fold's training data, one take per horizon. Positive edge with |t| ≥ 2 is worth a strategy test; it does not include queue position, inventory limits or our own impact.
