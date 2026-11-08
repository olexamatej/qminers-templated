# Forecast elasticity under visible-depth depletion

Who: LufyCZ / gpt-6-astra / xhigh (runner detected).
Parent: C006 + TSL20, `20261108T043535009620Z-774ef3edce7c`.
Train-only five expanding folds, initial fraction .375. Parent weights fixed,
available at 1350 s. Public-only native feature pack and previously recorded
market-only parent observations; no new data source or trading variant yet.

Static book direction and deeper IOC completion have failed. This is a distinct
hypothesis: the *same directional forecast* may be worth more after depth drains.
Let D be total visible market quantity and Dlag its value at or before t-1 s.
Primary X = parent_pred * 2*Dlag/(D+Dlag). Multiplier is bounded [0,2], direction
unchanged, no fitted threshold or chosen depletion boundary. Missing/invalid book
or segment discontinuity gives missing features. Public depth has a 20-tick
boundary, so changes are visible-liquidity changes, not full-book cancellation.

Fixed diagnostics only: parent_fv times the same multiplier; parent_pred times
log1p(200/D), where 200 is the parent's maximum full inventory reversal. No depth,
scale or window sweep. Controls: parent_pred, parent_fv, parent_r3, and
parent_pred times causal five-second realized volatility. The volatility interaction
guards against rediscovering the parent's existing volatility regime.

Use corrected signal_lab: 100 ms grid, +5 ms entry, 1 s primary / 5 s secondary,
95% magnitude threshold and sign fitted on each expanding prefix with purged
labels. Primary information gate: positive executable edge t>=2, positive raw IC
in at least 4/5 folds, mean residual IC>=.02 and positive incremental R². A failed
primary archives the hypothesis; diagnostics cannot replace it after inspection.

If passed, fit one initial-prefix residual coefficient, then test one correction
only on the parent's take forecast plus OFF/reversed controls. Keep the parent's
quote, inventory, pending-order and risk mechanics. Native economic gate: >=2%
gain, paired t>=2, >=3 winning folds, no increased penalty or sampled drawdown.
No validation/test, full-tape replay, submission or external data.
