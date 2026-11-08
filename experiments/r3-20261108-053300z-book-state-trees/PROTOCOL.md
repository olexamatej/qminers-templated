# Nonlinear public-book residual model

Who: LufyCZ / gpt-6-astra / xhigh (runner detected).
Parent C006 + TSL20 `20261108T043535009620Z-774ef3edce7c`.
Round 3 train only, initial model prefix ends before 1350 s, five expanding scored
folds [1350,1800) through [3150,3600). Fixed fitted model available at 1350 s.

Prior linear book-direction, sweep and depletion-multiplier screens failed. The
old seven-feature correction also did not improve current C006 rank IC. This is a
different model family: nonlinear conditional residuals of multi-level book shape.

Public market inputs, excluding own orders:
- Existing-state inputs: parent take score, parent raw forecast, FV, R3 residual,
  five-second volatility, last mid-change direction, log time since mid change,
  tanh signed market trade flow over 100/300/1000 ms (scales 300/500/1000).
- Book inputs: for distances <=0/1/3/7/19 ticks from each market touch, log total
  volume, bid-minus-ask volume imbalance and order-count imbalance; ask-minus-bid
  next occupied level gap; bid-minus-ask largest-order share; bid-minus-ask
  volume-weighted distance from touch. Missing second levels use the visible
  20-tick boundary, explicitly a censored gap rather than an execution price.

Observe a market-only native replay, recording the first newly computed state per
100 ms bucket. State computation/inference is throttled to at most once per 10 ms;
the trading policy uses the most recent residual. Labels are one-second midpoint
change from +5 ms entry, sampled on signal_lab's causal 100 ms grid. Fit labels
must end before 1350 s; skip the initial 60 s of cold forecast state.

Fit OLS on (constant, parent take score, FV, R3, parent score × volatility) in the
initial prefix, then fit its residual with HistGradientBoostingRegressor:
loss=squared_error, learning_rate=.05, max_iter=100, max_leaf_nodes=7,
max_depth=3, min_samples_leaf=200, l2_regularization=10, max_bins=64,
early_stopping=False, random_state=0. Exactly two fits: all inputs versus only
the first ten existing-state inputs. No hyperparameter or feature-selection grid.
Both use the same samples and target. Models remain frozen across scored folds.

Correction is 0.5*tanh(model_prediction/0.5), a fixed bound equal to the parent's
volatile take threshold. Primary information gate: corrected full score improves
mean one-second IC by >=.005 versus parent and improves >=4/5 folds; its residual
IC versus the parent OLS control >=.02; full score beats existing-state-only mean
IC and >=3/5 folds; full corrected score has positive executable edge t>=2.
Report five-second diagnostics without changing the primary horizon. A failed
information gate stops native variants and closes this model recipe.

If passed, export numeric tree arrays into the single strategy file; verify
predictions against sklearn. Native variants: OFF, FULL, STATE_ONLY, MIRROR full
residual. Quote/pull forecasts, calibration, thresholds, sizing, pending-order
rules and execution stay unchanged. Economic gate: >=2% gain, paired t>=2,
>=3 winning folds, no higher penalty/DD, and primary better than mirror.

Tests: symmetric books, own-order exclusion, gaps, feature ordering, finite inputs;
independent 200 s prefix replay; model/label cutoff provenance; exported predictor
parity (including tree default missing direction); OFF all metrics/curves parity.
Explain take turnover, spread versus carry and important parent PnL periods.
No validation/test, full-tape replay, external data or submission.
