# Condition fresh-value disagreement on quote age

Decision: **investigate as a reusable signal; retain the measured standalone policy
as experimental, with trading opt-in for each strategy**. Do not enable it across
all strategies or reserve a fixed inventory allocation by default.
Recorded 2026-11-08 by LufyCZ / gpt-6.1-sol / high (session attribution).

## Claim and causal hypothesis

The reusable observation is a disagreement between value inferred from recent
quotes and prices still offered by older resting orders. Quote age, available
quantity and fresh-quote support condition that disagreement. The hypothesis is
that some participants update their quotes sooner than others, leaving executable
liquidity at an earlier value. This explanation is plausible, not a verified model
of one bot: order IDs identify orders, not participants, and inferred value is not
observed latent fair value.

For an estimated fresh-quote value F, expose raw buy edge `F - market_ask` and raw
sell edge `market_bid - F`, together with the old-volume fraction, age lower bound,
fresh sample counts and observation time. These are observations, not calibrated
probabilities or expected round-trip profit. An old quote alone is not a trade.

### Worked price and execution example

Illustrative numbers, not an additional measured tape episode: recent bid quotes
99/99 and ask quotes 104/104 give a median-based center `(99 + 104)/2 = 101.5`.
Suppose 80 lots remain offered at 100, continuously observed for 120 ms, and all
support/warm-up conditions are met. The raw buy edge is 1.5 ticks. A 25-lot IOC at
100 can take that liquidity only if it survives the 5 ms activation delay.

If it fills at 100 and the later executable exit bid is 101, a complete 25-lot
round trip earns `25*(101-100) = 25`, before any inventory penalty. If the later
midpoint is 100.5 but the bid is only 100, midpoint markout is +12.5 while an exit
at that bid realizes zero. The exit has its own 5 ms delay. Thus a fresh-value
disagreement, a favorable fill markout and actual trading profit are separate claims.

## Verified mechanics and proposed integration

The [simulator](../../simulator/simulator.py) verifies FIFO matching, 5 ms
send/cancel/modify latency and private per-match fills. A pending cancel still
reserves exposure. For example, inventory +60 and 30 remaining buy lots leave only
`100 - 60 - 30 = 10` lots of additional buy capacity inside the penalty-free band;
requesting cancellation does not immediately make room for 25. Closing/opening
roles are defined in [their own accounting decision](opening-and-closing-quantity.md).

The following is a **proposed shared interface**, not an already extracted module:

1. A read-only `observe(snapshot, trades)` module maintains quote history and returns
   an opportunity or no signal. Return side, limit price, observed old quantity,
   raw edge, timestamp and supporting evidence. Exclude our orders from estimation;
   retain the actual market liquidity for execution accounting. Quote disappearance
   can be a depth-window change, so age means continuous-observation lower bound.
   The R3 numeric-ID high-water check distinguishes inserts from old-depth reveals;
   revalidate or replace that feed-specific assumption on another feed.
2. One account/order manager owns actual inventory, order submission and private
   fill accounting. Both the base strategy and this signal propose intents through
   it. Count pending sends and cancels, tag fills by purpose and book them once.
   Start with spare capacity and preserve existing order priority. On expiry,
   reconcile the stale intent's remaining commitment with the account and base
   intent; do not blindly flatten the whole account or issue duplicate exits after
   another action has already offset exposure.
3. Share observation and diagnostics across future strategies; enable trading only
   after a matched strategy-specific test. Maintain shared source during research,
   inline it for the single-file submission and verify export parity. Shared
   machinery does not establish portable alpha or universal timing/size settings.

The [current C003 source](../../strategies/hybrid_mm_r3_regime_fv.py) already uses a
fresh-quote value estimate (`FV_MODE=3`, `FV_WEIGHT=0.5` at recording time). Adding
the same value estimate again could double-count it. The next hypothesis should
test the additional age/availability interaction or execution selection, rather
than assume that another fair-value contribution improves the forecast.

## Specific Round 3 configuration and observed findings

All figures below are public **Round 3 train** development results on dataset
[1021586b…](../datasets/1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15.json).
The native protocol used five expanding folds, initial train fraction 0.375,
reconstructed prefix books and cold accounts/detectors. PnL sums approximately
37.5 scored minutes at 1350–3600 seconds, not one continuous 100-minute replay.
Existing inherited weights were fixed; the stale detector itself fitted no model.
These are repeatedly explored data, not independent or private confirmation.

| Setting | Value in this case, not a universal default |
| --- | --- |
| Fresh value | Half the sum of median fresh bid and ask prices |
| Fresh history/support | Trailing 100 ms, at least two inserts on each side |
| Old-liquidity condition | Continuously visible for at least 100 ms; at least 50% of opposite-touch lots |
| Entry | At least 1 tick raw edge; spread at most 4 ticks; IOC at the touch, no slippage allowance |
| State timing | 200 ms warm-up; 50 ms entry cooldown; reset detector on invalid book or callback gap above 1 s |
| Standalone exposure | One packet at a time, at most 25 lots; all inherited trading branches disabled |
| Exit | After 1 s from first actual fill, opposite-touch IOC; retry partial exits after private completion/cancellation |
| Latency | 5 ms on both entry and exit |

### Supporting evidence

The [first coupled screen](../r3-20261108-011000z-stale-liquidity/README.md) selected
607 filled lots across 26 extra IOC orders, averaging +0.5066 ticks/lot at one
second. Removing the age filter produced a -1.900 ticks/lot cohort and lowered
whole-policy PnL. These fill-conditioned cohorts differ in selection and inventory;
they support further investigation, not a causal estimate of age alone.

The [capacity/complete-trade study](../r3-20261108-012500z-stale-capacity/README.md)
then measured the detector on an isolated account with actual exits:

| Standalone policy | Net PnL | Completed-packet cash | Positive folds | Penalty | Max sampled fold drawdown |
| --- | ---: | ---: | ---: | ---: | ---: |
| Aged entries, 1 s IOC exit | **11898** | **11940** | **5/5** | **0** | **1118** |
| Mirrored entry signal, same IOC lifecycle | -22859 | -22784 | 0/5 | 0 | 9604 |
| No-entry control | 0 | 0 | 0/5 | 0 | 0 |
| Aged entries, passive one-tick target then timeout IOC | 2490 | 2532 | 4/5 | 0 | 1256 |

The [exit study and original runs](../r3-20261108-013500z-stale-passive-exit/README.md)
document the passive-target comparison. The selected IOC fold PnLs are
**37, 1525, 7028, 1113, 2195**. There are 540 completed packets. Folds 1 and 2 end
short 25 and long 25 respectively, valued separately against their terminal books;
that explains net PnL 11898 versus completed cash 11940. Do not net positions across
reset accounts. The largest fold supplies 59% of profit.

The [frozen standalone source](../r3-20261108-013500z-stale-passive-exit/frozen/stale_round_trip.py)
and [five-fold export parity](../r3-20261108-013500z-stale-passive-exit/frozen/parity.json)
preserve the selected implementation. The export reproduces full economic metrics,
curves, ordered actions and private events of reference run
[20261108T014022087320Z-4bd8fe1ef97e](../runs/20261108T014022087320Z-4bd8fe1ef97e/request.json).
This is packaging verification, not additional independent performance evidence.

### Contrary evidence and rejected integrations

| Coupled policy on joint6 | Net PnL | Difference from full-capacity joint6 |
| --- | ---: | ---: |
| Original joint6 | 165590 | 0 |
| Add original aged-touch takes | 165511 | **-79** |
| Reserve 25 lots, stale trading disabled | 121334 | -44256 |
| Reserve 25 lots, aged-touch takes enabled | 154763 | **-10827** |

The stale signal adds 33429 against the reserve-only control, but does not recover
the cost of restricting the original policy. Standalone 11898 is **not** an additive
gain on top of joint6. Sources: [original coupled screen](../r3-20261108-011000z-stale-liquidity/summary.json)
and [nine-policy capacity records](../r3-20261108-012500z-stale-capacity/summary.json).

The passive target also reduced profit and increased drawdown. It changed holding
time and later entry selection, so the difference is not a pure estimate of saved
exit spread. The selected IOC policy still **failed its fixed 1000 sampled-drawdown
gate** at 1118. Do not promote it merely because net PnL is positive or five folds
are positive; sampled drawdown can also miss intrasecond losses.

## Consequence and what would change the decision

Retain the detector, full-cost packet lifecycle and counterexamples as reusable
research mechanisms. Do not adopt the standalone trading policy universally,
hard-code a permanent 25-lot reserve, identify a participant from order IDs, or add
its PnL to another strategy's score. No submission or current-incumbent integration
was authorized by this record.

For the next integration, register a fixed train-only test on the **current** parent:
unchanged baseline, observation-only exact parity, shared-manager trading, and an
age-free or direction control. Judge combined net PnL, fold consistency, concentration,
penalty and drawdown after all pending-order/exit costs. Record how often signals
overlap existing takes or lack capacity. Compare the age/value interaction with the
parent's existing fresh-value forecast to check for duplicate information.

Adopting trading by default would require a positive combined-account contribution
within a predeclared risk budget, plus evidence on different base-strategy families
and separately authorized frozen-candidate confirmation on new data. If the signal
adds no value after those controls, reject the generic trading response while
retaining useful diagnostics. Recheck quote-ID semantics, visible-depth treatment
and timing on a new round/feed. None of this authorizes opening additional data.


## Combined-account follow-up: current-best C006, 2026-11-08

The [matched integration experiment](../r3-20261108-021500z-c006-stale-overlay/README.md)
now tests the previously proposed spare-capacity interface against C006 itself.
Keep the observation/accounting pattern, **do not enable its trading overlay by default**:
C006 earns 221017.56, aged timed integration 221127.56 (**+110 / +0.0498%**),
and parent-exit-only integration 221380.56 (**+363 / +0.1642%**). Both win 3/5
paired train folds; penalty 665.44 and sampled DD 9212 remain unchanged. Primary
fails its predeclared 2% gain gate. Mirrored integration earns 181137.56 (-39880),
so correct signal direction matters without establishing useful incremental alpha.

The primary fills 1079 stale-entry lots: 806 reduce pre-existing opposite inventory,
273 open stale inventory. Parent fills close 191 of those opening lots; timeout
IOCs close 82. All stale packet ledgers end flat; base account inventory remains.
Shared fills are booked once. Pending parent closes, including cancel-in-flight,
reserve inventory before the timeout may submit another close. This is a concrete
implementation of the worked account reconciliation above, not a sum of two PnLs.

45245 of 47826 signal callbacks hit the spare-capacity constraint (repeated
callbacks, not independent opportunities). Filled stale entries still average
+0.6057 tick/lot 1s midpoint markout, yet account gain is negligible. This supports
testing marginal account contribution before porting a profitable standalone
signal. It does not prove alpha overlap is the sole cause, nor that a fixed
reservation helps; the prior reservation experiment is counterevidence.

Evidence is five native expanding train folds, initial fraction .375, same frozen
25-lot/100ms-age/100ms-history/1s-exit values, unchanged C006 weights and exact
disabled metrics/curve/action/private parity. The report and summary preserve
sources, controls, rejected gate and full run links. This adds no validation or
private scoring confirmation. Reconsider trading only for a distinct allocation
or selection mechanism with a new fixed budget and matched baseline; reuse the
causal observer, purpose tags and shared-account reconciliation now.
