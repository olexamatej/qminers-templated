# Why the carried-over strategies lost on Round 2

Attribution: LufyCZ / gpt-6.1-sol / xhigh. Registered before additional replay in the [experiment report](README.md#diagnostic-follow-up-registered-before-additional-replay). Two observation-only replays exactly reproduced every original SimulationResult field, all 2193064 events, the final market timestamp, and reconstructed fill-ledger cash, inventory and volume. No trading policy or coefficient changed.

## Measured failure

The ordinary quoting policy is being adversely selected: after our quotes trade, the market subsequently moves against those fills. HB5/V/G share the original Round 1 forecast and quoting core. They are related policy variants, not three independent models.

During minutes 60–70 the midpoint fell **363 ticks**, and HB5 lost **90564.26**. Its sampled mean prediction was **+0.101 tick** for the one-second horizon, while the sampled realized activation-adjusted one-second midpoint move averaged **-0.618 tick**; forecast/target correlation was **0.0011**. Mean inventory was **+7.34 lots**, mean absolute inventory **78.84**, and inventory was at or beyond +/-100 for **56.42%** of elapsed time. Positive and negative positions alternate; these means alone do not decompose inventory PnL.

The final ten minutes were also adverse despite only **+7 ticks** net midpoint change: midpoint range was **179.5 ticks**, and HB5 lost **47011**. A simple explanation based solely on the net downtrend is insufficient.

| Strategy / interval | Regular quote quantity with complete 1 s mark | Signed 1 s midpoint markout, ticks/lot |
| --- | ---: | ---: |
| HB5, whole tape | 1201633 | -0.1286 |
| HB5, 60–70 min | 174648 | -0.5569 |
| HB5, 90–100 min | 131234 | -0.4821 |
| G, whole tape | 1205332 | -0.1651 |
| G, 60–70 min | 172757 | -0.6399 |
| G, 90–100 min | 132026 | -0.6064 |

Regular quote order kinds exclude take-replace IOC and emergency unwind. “Quote” describes policy role, not a separately verified resting-maker classification. Markout is signed, quantity-weighted `(future midpoint - execution price)` at fill +1 s, matched as-of the target timestamp and excluded after EOF. Negative values mean buying before price falls or selling before it rises. Markouts overlap across fills and do not sum to realized PnL.

## The gates leave passive risk running

HB5's online calibration changes its IOC threshold and can stop takes below ratio 0.3. Source inspection verifies that it does **not** attenuate the prediction in passive fair-value quoting or reduce its inventory band. Median calibration ratio during minutes 60–70 was **0.536**, implying a typical take threshold near 0.85/0.536 = **1.59 ticks**, while passive FAIR_K remains 0.75. The ratio was below the take stop threshold in **35.4%** of forecast samples in that interval. These are roughly 100 ms event-time samples, not exact time-weighted gate fractions.

HB5 filled **107360** take-replace IOC lots across the tape, versus G's **218932**. In the final ten minutes: **260 versus 22329**. Executed IOC orders had positive observed one-second markouts: **+0.667 ticks/lot HB5**, **+0.821 G** over the tape; **+1.038 and +1.229** in the last ten minutes. Useful tail associations remain even while ordinary quotes lose. This supports investigating the protection's coverage of passive quotes, rather than declaring every prediction useless.

G loses **47589.64 less than HB5**. G→V changes a bundle of gates/calibration, while V→HB5 adds ENTRY and improves PnL by **6377**. The bundle, changed order paths and shared-book interaction prevent attributing the whole gap specifically to calibration without a controlled ablation. Positive markouts on executed IOC orders do not establish that blocked opportunities would have been profitable.

## Accounting checks and limits

HB5's penalty is only **937.74**, against a **57925.74** loss. Terminal liquidity-sweep valuation costs only **14.50** versus midpoint valuation. G's corresponding numbers are **2326.10** and **23.00**. Neither penalties nor terminal sweep valuation explains the headline losses. Instrumented replays exactly matched the originals; a separate new native/Python parity check was not performed.

The frozen forecast retains positive signed-move and tail association over the whole tape; its failure is especially severe in the crash. We have not established that retraining alone fixes the trading policy. Earlier refitted fold totals are not a controlled refit ablation because windows and account resets also differ.

Decision: archive the diagnostics; no strategy changes, parameter search, promotion or submission. A next focused experiment could test reduced passive exposure when forecast skill weakens, separately from coefficient refitting. That is a proposed experiment, not a measured improvement.

Evidence: [HB5 exact replay](diagnostics/20261107T184932Z-hb5/outcome.json), [HB5 regular quote refinement](diagnostics/20261107T184932Z-hb5/refined.json), [G exact replay](diagnostics/20261107T184933Z-g/outcome.json), [G refinement](diagnostics/20261107T184933Z-g/refined.json). Each directory retains request.json, artifacts.json, strategy.py and the captured diagnose.py. Bulk observations remain in ignored logs with hashes in artifacts.json. The [current driver](diagnose.py) differs from the captured version only in placing bulk CSVs under ignored logs and recording their hashes; no trading rerun was needed for that output-path change.
