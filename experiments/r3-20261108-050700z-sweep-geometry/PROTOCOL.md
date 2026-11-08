# Visible sweep geometry

Attribution: LufyCZ / gpt-6-astra / xhigh (runner detected).
Parent: C006 + TSL20, `20261108T043535009620Z-774ef3edce7c`, PnL 226292.56.
Round 3 locked train only, five expanding folds, 0.375 initial fraction.

The previous live-quote screen failed. This is a different mechanism: liquidity
required to traverse the book, including gaps behind the touch. No age/window grid.

Primary feature: ask-side minus bid-side average slippage from the respective
touch when sweeping 1000 lots of visible market orders. Missing visible quantity
is assigned a fixed 20-tick cost, a censored liquidity proxy, not an executable
price claim. Larger positive values mean upward liquidity is easier to exhaust.
1000 is the competition's maximum potential inventory, fixed before measurement.
Own orders are excluded. Empty/crossed books produce missing features.

Diagnostics fixed in advance: the same 100-lot sweep asymmetry, fraction of the
1000-lot sweep missing on ask minus bid, and bid-minus-ask quantity imbalance
excluding the touch and next tick. These cannot substitute for a failed primary
feature. No sweep-size or depth grid follows a failed primary screen.

Sample the first public callback per 100 ms bucket, join causally to the existing
market-only parent forecast observations. Use signal_lab's 5 ms entry latency,
1 s primary and 5 s secondary horizons, prefix-fitted 95% magnitude thresholds.
Controls: parent_pred, parent_fv, parent_r3. Require primary positive take edge
with t>=2, positive raw IC in at least 4/5 folds, mean residual IC>=0.02 and
positive incremental R². Otherwise archive without changing trading.

If passed, fit one initial-prefix linear residual forecast correction and add it
only to the parent's take forecast. OFF/ON/reversed, no weight sweep. Economic
gate: >=2% PnL gain, paired t>=2, no increased penalty or sampled drawdown.
Preserve every account, quote, pending-order and risk control.

Unit checks cover hand-computed sweep prices, gaps, censored quantity, own-order
exclusion and empty books. Signal prefix checks must pass. For interpretation,
summarize features in the parent's three worst/best 30 s train blocks; these are
retrospective descriptions, not triggers or independently selected evidence.
No validation/test, full-tape replay or submission.
