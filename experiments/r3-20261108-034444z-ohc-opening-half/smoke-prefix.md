OHC implementation smoke report

Only experiments/r3-20261108-034444z-ohc-opening-half/strategy.py was edited. All artifacts are under /tmp/qm_codex. No research runner, git mutation, worktree, submission or additional tape was used.

Changes: constructor/state lines 195–224; on_order_book_change reset/depth lines 474–541; _side and OHC helpers lines 1012–1128; on_private_order_update lines 1173–1230; stats lines 1231–1239. Parent _take, _guard, _unwind and gated decision logic remain unchanged.

Q_RUN=3646: no-user replay, 400000 rows, 0.001095–1011.641496 seconds, both market-only D_s(3) sampled at every callback, n=800000. Linear-interpolated 75th percentile = 3646.0, rounded to integer. Empty sides contribute zero.

| Variant | PnL | Fills (distinct IDs) | Penalty | Volume |
|---|---:|---:|---:|---:|
| parent_trace | 73982.05 | 1371 | 314.95 | 165190 |
| off_trace | 73982.05 | 1371 | 314.95 | 165190 |
| p | 73982.05 | 1808 | 314.95 | 165190 |
| m1 | 71992.05 | 1650 | 264.95 | 151124 |
| m2 | 68953.00 | 909 | 50.00 | 92638 |
| run | 71073.05 | 1424 | 264.95 | 132246 |
| flip | 70048.00 | 1231 | 150.00 | 118462 |
| m1_python | 71992.05 | 1650 | 264.95 | 151124 |

| Variant | O sent | C sent | OHC removal requests | Requested lots removed | Modify sent/confirmed/rejected | Opening/closing fill lots |
|---|---:|---:|---:|---:|---|---|
| p | 3524 | 3219 | 0 | 0 | 0/0/0 | 44606/45944 |
| m1 | 2723 | 3115 | 1083 | 101919 | 46/46/0 | 37251/41923 |
| m2 | 2858 | 1874 | 1603 | 156399 | 26/26/0 | 5278/21728 |
| run | 2626 | 2801 | 1514 | 142410 | 45/45/0 | 26335/35560 |
| flip | 5392 | 2272 | 1577 | 146330 | 72/72/0 | 18385/29605 |
| m1_python | 2723 | 3115 | 1083 | 101919 | 46/46/0 | 37251/41923 |

Checks: disabled parent parity and native/Python mode-1 parity are byte-identical for result.json, stats.json, trace.json (ordered sends/cancels/modifies, fills, guards), and pnl.csv. Mode 1 exercised 46 confirmed modifies. Scratch assertions cover splitting, FIFO/price trimming, partial fills before modify rejection, confirmed modifies, no duplicate pending modify, modify-off cancellation, rearm, dust top-up, MAX_ORDERS, mode-2 keep and non-reducing isolation, gap/invalid reset, market-only depth, dynamic fill-role classification, and AST allowed imports/names.

OHC-P diagnosis: exact economic parity; aggregated private fills match by timestamp, direction, price and passive/nonquote channel. Distinct filled IDs increase 1371→1808 (+437), fill callbacks 2662→3096, passive sends 5170→8388, cancellations 4599→7388. Guard calls that issue cancellations increase 17→24 because the closing/opening split creates intermediate fill callbacks. No observed economic effect from those calls or MAX_ORDERS. n_sent is diagnostic, not a decision input. No parity workaround was needed.

Clarifications: reset uses a negative sentinel rather than literal zero so that a reset never creates an initial 100 ms block. Removal counters measure OHC-requested reductions, not confirmed cancellation quantities (fills can race 5 ms latency); unrelated parent cancellations remain in cancels. Opening/closing fill counters dynamically classify all passive quote fills by inventory before the fill, including opening-order fills after a closing order has reached zero. The user-specific smoke implementation instructions supersede the design-card walk-forward/research workflow.

Concerns: every active mode loses PnL on this smoke prefix; this is implementation validation, not an out-of-sample statistical screen or promotion. Preserve parent cancel-latency/oversubscription risks. Rejected-modify path passed a synthetic lifecycle check; smoke mode 1 had zero rejected modifies.

Final source SHA-256: 96ea17288abc81bc6765ccb0315311da388a76b33a6a4aef217bce6c93ca826f
