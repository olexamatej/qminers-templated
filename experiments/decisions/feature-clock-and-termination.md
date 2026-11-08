# Give every feature an explicit clock and termination rule

Decision: **adopt an explicit lifecycle contract; investigate numerical timings per feature**.
Recorded 2026-11-08 by LufyCZ / gpt-6.1-sol / xhigh (session attribution).

## Claim and mechanism

A feature definition includes its information window and evidence requirements.
A response also needs an observable entry, recovery condition, maximum duration,
cooldown and behavior at data gaps. Those choices determine how long capacity is
restricted and when it becomes available again. A more confident reading does not
by itself prescribe a faster reaction or a longer hold.

**Verified implementation:** the [bounded recorder](../r3-20261108-005942z-feature-sensitivity/feature_state.py)
uses `(t-window,t]`, full-window warmup, distinct entry/recovery thresholds,
callback-observed deadlines, 20ms cooldown, and invalid-book/>1s-gap resets.
Those constants describe the experiment, not a universal optimum.

**Hypothesis to investigate:** useful information lifetime and response persistence
differ by feature and parent. A measured timing preference does not establish the
market process that caused it.

## Worked lifecycle example

Illustrative callback sequence: both books have valid history from 0ms. At 300ms,
20 buyer-initiated lots arrive. Both a 50ms and a 200ms flow window are warmed;
their signed/total ratio is 1, above entry .7, with the 20-lot guard met. Both enter.

At a 360ms callback with no new trades, `(310,360]` contains no volume for the
50ms rule: ratio 0 crosses recovery .2. The 200ms rule's `(160,360]` still contains
the 20 lots and stays active. The threshold is identical; the clock changes the exit.

Its 500ms maximum duration sets a deadline at 800ms. If the next callback after
360ms arrives at 900ms, the rule observes timeout at 900ms. It did not receive an
800ms timer callback, and must not backdate an executable response to that deadline.
This is an example, not a claimed tape episode.

## Supporting and contrary evidence

**Observed results:** [50ms flow](../runs/20261108T011109317375Z-f7e41684ca3c/outcome.json) lost 142;
[200ms flow](../runs/20261108T011109332145Z-9be4dcd707c9/outcome.json) gained 2,469
in all five paired folds. The [100ms center](../runs/20261108T011040900887Z-b60fc4e97a3f/outcome.json)
gained 1,345. Window choice changed both activation coverage and termination.

Longer is not a general prescription: [quote-age 20ms](../runs/20261108T012750114045Z-ab170cd0ff1c/outcome.json)
gained 1,746, while [40ms](../runs/20261108T012750108397Z-7c5ee56b7d47/outcome.json)
gained only 964. [Slower momentum recovery](../runs/20261108T012650251666Z-3c868a3b9fec/outcome.json)
increased gain to 3,134 but raised penalty to 550. Timing needs a policy/risk test.

## Data scope and limits

Round 3 public train `[1095, 3600000000)` microseconds; five expanding scored folds,
fresh flat accounts and fixed joint6 weights. Changes were paired against the
[same 165,590-PnL parent](../runs/20261108T011040902208Z-dfcd3b07347d/outcome.json).
The [one-factor plan](../r3-20261108-005942z-feature-sensitivity/plan.json) fixed all
settings before measurement. Event means weight callbacks rather than elapsed time.
The tape is exposed development data, and no timing was proven optimal or portable.

## What would change the decision

Re-estimate timings after a change in signal information lifetime, callback cadence,
latency, parent execution or round. Change entry/exit/window dimensions separately
under a fixed budget and matched controls. A different feed with actual timer
callbacks requires a different deadline contract; retain explicit observation time.
