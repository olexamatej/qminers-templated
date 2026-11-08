# Book-aware IOC completion

Who: LufyCZ / gpt-6-astra / xhigh, detected by the runner.
Parent: C006 + TSL20, `20261108T043535009620Z-774ef3edce7c`, PnL 226292.56.
Round 3 locked train, five expanding folds, initial fraction 0.375, inherited
fixed coefficients available at 1350 s. Native execution, 5 ms delay.

The two preceding book-state directional screens failed. This is an execution
change using the parent's established directional signal, not another predictive
feature. Parent explain records 239932 requested taker lots and 203101 filled;
unfilled quantity alone is not evidence that filling it would be profitable.

Only at an existing forecast-approved take, after computing actual requested
quantity with the parent's pending-order accounting, extra tick budget is
`max(0, floor(sign*t_pred - threshold))`. Threshold is the existing effective
take threshold, including calibration and opening surcharge. Direction, sizing,
spread/quantity gates, cooldown, inventory controls and passive logic are unchanged.
Market snapshots are current public views and exclude own orders for planning.

Fixed variants:
- OFF (mode 0): byte-path parent behavior, no pricing change.
- Book-aware (mode 1, primary): walk opposite visible market orders within the
  forecast price budget. Stop when requested quantity is covered. Set limit at
  the deepest needed reachable price. If touch suffices, keep touch pricing.
- Budget-only (mode 2): spend the same forecast budget regardless of current
  depth, capped at 19 ticks (the public window's maximum visible offset).
- One-tick (mode 3): fixed one-tick extra limit, independent of book/forecast.

Mode 1 never invents liquidity beyond the public window and never exceeds the
forecast price budget. A wide limit still executes FIFO at actual resting prices.
Cancel/send latency, fills and own impact are measured by the native simulator.

Economic gate fixed before outcomes: primary >=2% PnL gain, paired t>=2,
penalty <=515.44, sampled drawdown <=9212, and positive gains in >=3/5 folds.
Controls are diagnostic, not replacements for a failed primary. No budget,
slippage or touch-depth grid after |t|<2. OFF must match all economic metrics and
fold curves exactly before inspecting ON outcomes.

Tests: both signs; sufficient touch keeps its price; thin touch walks only needed
levels; forecast budget blocks expensive liquidity; own orders are excluded;
unavailable visible depth is not extrapolated; pending-take and inventory sizing
remain unchanged; actual IOC type remains intact. Explain paired differences,
requested/filled lots, spread costs and inventory carry; inspect concentration
in parent best/worst 30 s blocks. These retrospective blocks do not define rules.
No validation/test, full-tape replay or submission.
