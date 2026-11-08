# Inventory-conditioned intervention value

Preregistered before action labels or candidate PnLs are examined.

- Parent: C003 SHA `8ae044a248c234fe0a7e2387b808294792155e4666adfe61f3d1cfd0b5584d8a`.
- Initial training prefix ends at 1,350,000,684 us. Freeze the action model there;
  base HB25 retains its ordinary expanding prefix refits in all five scored folds.
- Sample the first eligible callback at least one second after the last sample,
  after 60 seconds of history. Inventory magnitude >=5; no outstanding aggressive
  orders; valid two-sided market book. This includes ordinary and thin-book periods.
- Exact native replay forks at the first passive-side decision, after current
  features and ordinary take logic. Both actions inherit all account, book, queue,
  pending messages and strategy state. No reset or approximate fill model.
- Continue C003 versus cancel passive orders, use its flatten IOC and suppress
  fresh passive/forecast entries for one second, then resume C003.
- Label = (flatten PnL - continue PnL) / initial absolute inventory, after five
  seconds. Use native sweep valuation and EOF pending-message drain. Record exact
  actual endpoints; admit labels only if both remain strictly within the prefix.
- Features: absolute inventory/100, inventory-signed HB25 forecast, signed FV,
  spread, log reachable exit-side visible depth, log total visible depth, signed
  depth imbalance, existing volatility, log-depth change versus causal 1s EMA,
  and signed HB25/FV interactions with that depth change. Public observations only.
- One standardized linear ridge model, lambda=32, unpenalized intercept. No grid.
  Intervene if predicted incremental value exceeds 0.5 ticks per initial lot.
  The margin is an uncertainty allowance, not another subtraction of spread.
- Before economic evaluation, fit on the first 75% of the prefix, purging labels
  crossing the split, and report prediction value on its last 25%. Then freeze a
  model fitted on the entire initial prefix. This diagnostic separates only the
  action fit: the inherited HB25/FV weights use the whole initial prefix, so it
  is not independent out-of-sample forecast evidence. The five scored folds are
  the economic test. Do not claim incremental policy value from label accuracy.
- Economic variants: parent, OFF, learned, reversed action preference. All use
  the same availability annotation and five train folds. OFF must reproduce the
  parent exactly. Promotion requires >=2% gain, paired t>=2 and no increased
  penalty or sampled maximum drawdown. No widening of a failed model family.
- The strategy source, dataset, fit artifact and all attempts remain discoverable.
  No holdout or Arena action. Attribution comes from the runner.
