Baseline 20261108T044333120901Z-2716b62c7a82 (r3-20261108-043900z-inventory-action-value-parent); PnL 195389
Dataset 1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15; expanding-walk-forward-v1; reset accounts.
Weakest baseline fold: F4 [2700000273, 3150000136] us; PnL 26677.
Screen: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; counts: {'advance': 0, 'inspect': 0, 'stop': 3, 'repeat': 0}; excluded: 0

| Screen | Candidate / run | Δ PnL | Δ % | Paired t | Detectable | Wins | Penalty | Sampled DD | Reason |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| stop | r3-20261108-043900z-inventory-action-value-off / 20261108T044333123620Z-c5feed6d8ab1 | +0 | +0.00 | n/a | n/a | 0/5 | 460.47 | 9421 | gain below screen; gain not spread across enough folds |
| stop | r3-20261108-043900z-inventory-action-value-learned / 20261108T044426692750Z-ede2528a53e1 | -10955 | -5.61 | -3.45 | 6358 | 0/5 | 410.47 | 9871 | gain below screen; paired t -3.45 < 2: inside train noise; sampled drawdown exceeds budget |
| stop | r3-20261108-043900z-inventory-action-value-reversed / 20261108T044429920660Z-e6498c440e82 | -241232 | -123.46 | -5.79 | 83343 | 0/5 | 228.3 | 21208 | gain below screen; paired t -5.79 < 2: inside train noise; sampled drawdown exceeds budget |

Next question: Which different mechanism can address the baseline worst fold? No comparable variant passed; stop widening the same parameter grid.
Evidence: 20261108T044333120901Z-2716b62c7a82

Train-only development screen. No automatic promotion, new runs, holdout access or full-tape inference.
