# R2 refit results (headline)

F4 **PASS**, F5 **FAIL**; joint prediction **FAIL**. F5 high-vol markout exceeds low-vol at both horizons. No inference that markout equals trading PnL.

Attribution: Dominik Huml / gpt-6.1-sol / low. Prediction commit: `aa3b86fda58109c7768a12c5a18dae4356ab681f`; refit implementation: `0d27627e`.

## Volatility terciles: passive fills

| Fold | trailing 10s sum abs delta mid | lots | eligible lots 1s / 5s | 1s ticks/lot | 5s ticks/lot |
|---|---|---:|---:|---:|---:|
| F4 | low <=13 | 38659 | 38468 / 37981 | +0.2579 | +0.2439 |
| F4 | middle (13,28] | 29450 | 29450 / 29450 | +0.0384 | +0.2843 |
| F4 | high >28 | 6984 | 6984 / 6984 | -0.3126 | -0.7347 |
| F5 | low <=13 | 26777 | 26577 / 26577 | +0.2150 | +0.4133 |
| F5 | middle (13,28] | 45552 | 45352 / 45008 | +0.0921 | +0.0517 |
| F5 | high >28 | 4668 | 4668 / 4668 | +0.3220 | +0.5121 |

Fixed cutoffs: low <=13, middle (13,28], high >28 ticks. Volatility is measured at the last public callback at/before fill, using the same HB5 b1/a1 midpoint series as the parent diagnostic. First 10 seconds of each fold are excluded from the volatility table to avoid incomplete trailing windows. No new thresholds were fitted. F1–F3 parent report clamps horizons at fold end; here horizons without a future observed midpoint inside the fold are excluded, so this is deliberately not a numerically identical boundary convention.

## Send-time calibration

Cells: total lots; lot-weighted 1s / 5s markout (ticks). Empty cells have no fills. Separate horizon denominators are retained in calibration.csv and results.json.

| s·pred at send | actual liquidity | fill inventory role | F4 lots; 1s / 5s | F5 lots; 1s / 5s |
|---|---|---|---:|---:|
| <=-.5 | maker | increase | 1431; -0.8202 / -0.4430 | 1607; -0.1114 / +0.2698 |
| <=-.5 | maker | reduce | 2335; +1.7094 / +1.7272 | 1465; +0.6427 / +0.5523 |
| <=-.5 | maker | flip | 9211; +0.0024 / -1.3812 | 6190; +0.0950 / +0.3300 |
| <=-.5 | taker | increase | 0; — / — | 0; — / — |
| <=-.5 | taker | reduce | 0; — / — | 0; — / — |
| <=-.5 | taker | flip | 0; — / — | 0; — / — |
| (-.5,0] | maker | increase | 2201; -0.0093 / -3.0858 | 3325; +0.4532 / +1.7737 |
| (-.5,0] | maker | reduce | 2902; +0.4701 / +1.7599 | 2590; +0.3676 / -2.7965 |
| (-.5,0] | maker | flip | 8560; +0.2926 / +0.3114 | 12946; +0.6267 / +0.6014 |
| (-.5,0] | taker | increase | 6; -1.5000 / -0.5000 | 0; — / — |
| (-.5,0] | taker | reduce | 66; +0.5000 / -2.5000 | 0; — / — |
| (-.5,0] | taker | flip | 0; — / — | 0; — / — |
| (0,.5] | maker | increase | 3893; -1.3798 / -0.2386 | 3939; +0.2191 / +0.9473 |
| (0,.5] | maker | reduce | 3763; +0.6296 / +1.7331 | 3317; -0.6135 / -1.2400 |
| (0,.5] | maker | flip | 14337; +0.0920 / +0.5573 | 11479; -0.1787 / +0.3451 |
| (0,.5] | taker | increase | 0; — / — | 0; — / — |
| (0,.5] | taker | reduce | 28; +0.0000 / +8.0000 | 0; — / — |
| (0,.5] | taker | flip | 0; — / — | 0; — / — |
| >.5 | maker | increase | 5022; +0.1176 / +0.9860 | 4127; +0.0244 / -0.7010 |
| >.5 | maker | reduce | 4639; +0.4531 / +0.8512 | 5759; +0.5724 / +0.1439 |
| >.5 | maker | flip | 18592; +0.0864 / -0.1196 | 21762; -0.0070 / +0.2510 |
| >.5 | taker | increase | 2497; +0.0607 / +0.4994 | 846; +0.6761 / +0.6174 |
| >.5 | taker | reduce | 1710; +0.1523 / -0.4558 | 849; +0.1196 / +0.0471 |
| >.5 | taker | flip | 10671; +0.5245 / +0.7494 | 6937; +0.1178 / -0.5733 |

s is fill side (+1 buy, -1 sell). Prediction, inventory, touch and time are captured immediately before parent send_order; order ID is recorded on return. Role uses inventory before the individual match: increase if s·inv>=0, reduce if s·inv<0 without crossing zero, flip if inv_before·inv_after<0. Flat-to-position is increase; flattening exactly to zero is reduce. Maker/taker is joined to actual simulator trades by order ID, timestamp, price and quantity; every fill joins, and no user trade remains unmatched. Passive volatility categories follow parent strategy kind<8.

## Replay and checks

Native simulator imported from read-only lead checkout. Dataset SHA-256 `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`; strategy SHA-256 `f2747b98c75305e9d73efcecb9fdb62bce862259ee73be3e5bfa43cc7609bd58`. Fold fit contents and hashes, explicit config, windows, runtime and engine timestamps are in results.json. Folds and instrumented/plain replays executed sequentially. No scoring outside the two authorized windows or at/after 3600000000 µs. Prefix reconstruction is performed by simulator replay-window support.

- F4: PnL 13766.00, exact plain result equality; elapsed instrumented+plain 7.19s; warmup excluded passive lots 2027; last market timestamp 3149999173, engine final timestamp 3149999173.
- F5: PnL 19036.00, exact plain result equality; elapsed instrumented+plain 7.56s; warmup excluded passive lots 1674; last market timestamp 3599997532, engine final timestamp 3599997532.

Verification: exact PnL anchors and full result equality; native import and data hash assertions; every fill send-state and trade-role join; aggregate calibration lots/fills reconcile with raw fills and simulator traded_volume; final timestamp bounds. No strategy change or causal PnL claim follows from this fill-conditioned diagnostic. Overall prediction does not replicate across both folds.

Reproduce replay: `PYTHONPATH="$PWD:$L" PYTHONDONTWRITEBYTECODE=1 "$L/.venv/bin/python" research/r2_vol_oos_20261107/measure.py` with L as the lead path in measure.py (requires fresh F4/F5 output directories). Render and verify existing evidence: `python3 research/r2_vol_oos_20261107/report.py`. Historical fixed evidence is under fixed_historical/ and attempt1/, not headline. Raw fills/sends are each below 5 MB; large trade logs are ignored in final tree.
