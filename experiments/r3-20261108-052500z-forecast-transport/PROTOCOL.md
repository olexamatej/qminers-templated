# Forecast ranking versus take-policy scale

Who: LufyCZ / gpt-6-astra / xhigh (runner detected).
Parent C006 + TSL20: `20261108T043535009620Z-774ef3edce7c`, PnL 226292.56.
Round 3 train-only, five expanding folds, initial fraction .375, fixed inherited
weights and new calibration maps available at 1350 s. No validation/test.

Prior evidence: r3-20261108-043000z-c003-residual-forecast improved forecast IC and
inventory carry, but fixed take thresholds converted its changed scale into 80049
extra taker lots and a 23460 PnL loss. That report explicitly leaves a calibrated
take mapping as a separate hypothesis. The present depth-elasticity screen failed
and is not reused as a new signal or tuned further.

Reuse the frozen original seven residual coefficients, with no refit or weight
search: (-.383093, .190264, -.008742, -.009958, -.001257, -.317101, .481625) on
(tanh(flow1s/1000), flow1s/volume1s, dm1s, dm10s, dm60s, visible-depth imbalance,
tanh(flow100ms/300)). All inputs are public market state, own orders excluded.
Correct only the take score. Parent quote/pull forecasts and online calibration
receive the unchanged parent signal, as do its inventory and order managers.

Before economic tests, observe current-parent/raw scores in a market-only native
train replay. Check one-second corrected-score rank IC against the current parent
on the five scored windows and run signal_lab with the parent score as a control.
This tests transport of previously established information rather than claiming a
new standalone predictor. Proceed only if mean IC difference is positive, at least
three folds improve, and the corrected score's one-second executable edge is
positive with t>=2. Incremental IC/MSE and five-second diagnostics must be reported.
Otherwise archive before trading; no new weights.

Calibration uses only spread-one samples before 1348.995 s. Fit separate calm and
volatile maps: x = quantiles of |corrected score|, y = matching quantiles of |parent
score|, q=.01,.02,...,1 plus anchor (0,0). Interpolate monotonically, clamp beyond
the prefix maximum. Collapse duplicate x knots deterministically. Preserve sign.
This matches marginal score distributions on the fitting prefix, not actual trade
counts, which depend on serial dependence, inventory and gates and must be measured.

Fixed native variants:
- OFF: exact parent parity, new logic disabled.
- RAW: parent take score plus the frozen residual.
- TRANSPORT (primary): corrected score mapped back to the parent scale.
- MIRROR: sign-reversed residual with its separately prefix-fitted transport map.

Same calibration recipe and knots for both correction signs. No quantile count,
coefficient, horizon or threshold grid. Economic gate: primary >=2% PnL gain,
paired t>=2, >=3 positive folds, no greater penalty or sampled drawdown than parent,
and primary better than mirror. OFF must reproduce all metrics and fold curves.
No automatic submission. If weak, archive without widening this calibration family.

Checks: transport monotonicity, sign symmetry, identity, duplicate knots, finite
bounded output and prefix-only fitting provenance; signed residual matches the
standalone frozen formula; observer makes no trades; prefix replay invariant;
source hashes and runner attribution recorded. Explain native differences in
take counts/volume, spread and carry, especially parent best/worst PnL blocks.
