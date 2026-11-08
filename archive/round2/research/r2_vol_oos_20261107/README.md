# VOL21: F4/F5 out-of-discovery diagnostic

**Final scope: R2 fold-specific refit. F4 PASS; F5 FAIL; joint prediction FAIL.** See [headline tables and verification](RESULTS.md), [volatility CSV](vol.csv), [send-time calibration CSV](calibration.csv). Historical fixed-policy diagnostics are explicitly excluded from headline results.

## Prediction (committed before any replay)

Na HB5 fixed v F4 i F5 mají pasivní fills v horní třetině trailing 10s sum|Δmid| (práh 28 ticků, tercil z F1–F3) nižší lot-weighted 1s i 5s markout než fills v dolní třetině (práh 13).

Pass/fail se vyhodnotí na F4 a F5 zvlášť: oba horizonty musí být striktně nižší v high než low. Prahy jsou fixní, žádný refit.

Attribution: Dominik Huml / gpt-6.1-sol / low.

User-authorized diagnostic replay, fixed HB5, no strategy tuning or promotion. F4 [2700000016,3150000008), F5 [3150000008,3600000000) µs, Round 2 train only. Lead checkout is read-only. This task explicitly specifies this checkout and manual diagnostic protocol rather than experiment runner registration/merge.

Verification: compare full instrumented vs plain result and PnL per fold; assert native backend, exact dataset hash, horizon eligibility within fold, all fills join send-time records. Markout is signed future midpoint minus fill price, lot-weighted, and is not PnL. Boundary-censored horizons are excluded rather than clamped. Calibration uses prediction captured immediately before send_order; inventory role uses inventory immediately before each fill (flip when that individual fill crosses zero). Send inventory is separately retained. Maker/taker uses actual simulator trade matches, not the strategy order category. Volatility table retains the original passive strategy category (kind < 8).

Attempt 1 preserved under `attempt1/`: neutral diagnostic with strategy-category maker/taker proxy. Before finalizing, rerun with actual trade-role classification (attempt 2, root results); no thresholds or hypothesis changed. Volatility requires 10 seconds of callback warmup within each fold; no prefix feature values are fabricated.

## Binding scope amendment before refit runs

User changed scope to R2 fold-specific refit. The original prediction text and pass/fail criterion remain unchanged, but **headline results use only refit**. Set `COEF=tuple(fit["coef"])`, `INTERCEPT=fit["intercept"]` on instrumented and plain instances from lead run `20261107T183344112005Z-a7af836057c5/folds/{4,5}/fit.json`. Require PnL exactly F4 13766.00 and F5 19036.00 as well as full instrumented/plain result equality. No refitting or tuning here.

Fixed runs completed before amendment: `attempt1/` and `fixed_historical/` are historical diagnostics only. Fixed F4 PnL 13082, F5 22420; original fixed criterion passed F4, failed F5 (5s high > low). These are not headline results under the amended scope.
