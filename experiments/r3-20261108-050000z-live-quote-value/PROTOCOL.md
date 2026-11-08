# Live fresh-quote information screen

Parent: deployed C006 + TSL20, run `20261108T043535009620Z-774ef3edce7c`,
fixed inherited weights available at 1350 s; native five-fold expanding Round 3 train.
Previous work made progress by rejecting inventory flattening as an improvement:
the action-value policy lost 10955 with paired t=-3.45. This test changes information,
not the flattening thresholds or action model.

Track visible market orders at every public callback. A birth requires an ID above
the previous callback's high-water mark. Initial orders, old depth reveals, own
orders and first-observed sizes >=1000 do not enter the new quote-price estimate.
Disappearance removes a quote immediately; later reappearance does not reset birth.
The high-water mark also includes executed market taker IDs, without treating IDs
as participant identities. Reset continuity after an invalid book or gap >1 s.

After 500 ms warmup, primary signal is half the sum of mean bid/ask prices of
currently visible orders aged 20–500 ms, minus current midpoint. Require two
qualifying orders on each side. Fixed diagnostics: survivor count imbalance,
the same center with no 20 ms minimum age, and mature-minus-age-free center.
There is no age/window grid. Record first callback in each 100 ms bucket; align
causally by observation timestamp. Shadow parent sends no orders.

Use signal_lab's existing five expanding folds, 100 ms grid and 5 ms latency,
1 s and 5 s horizons, 95th-percentile absolute threshold fitted on each prefix.
Primary horizon is 1 s. Residual controls are parent_pred, parent_fv, parent_r3.
All threshold/OLS fits purge labels reaching the scored fold. The signal screen
must show positive executable edge with t>=2, positive IC in >=4/5 folds,
mean residual IC>=0.02 and positive incremental R² before trading it. A negative
screen archives the mechanism without widening the window/threshold/model family.

Snapshot-level tests cover initial orders, own-order exclusion, survival,
disappearance/reappearance, large walls and prefix invariance. Repeat the first
200 s independently and require identical saved prefix features. The signal_lab
causality check additionally verifies the as-of join on truncated inputs.

If the primary feature passes, use one initial-prefix fitted residual contribution
to the parent's take forecast, preserving existing gates, quote policy, sizing and
account management. Test OFF, ON and reversed correction, with no weight sweep.
The economic gate remains >=2% PnL, paired t>=2 and no increased penalty/drawdown.
No validation/test, full-tape replay or submission.
