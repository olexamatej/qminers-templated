# Use falsifying controls and verify that parameters change behavior

Decision: **adopt these checks; investigate the original OFI direction rather than accepting it from positive PnL**.
Recorded 2026-11-08 by LufyCZ / gpt-6.1-sol / xhigh (session attribution).

## Claim and mechanism

A positive change can arise from reduced exposure, timing or the rest of the policy,
rather than the feature interpretation being claimed. Use disabled, reversal and
appropriate timing controls to challenge that interpretation. Check actual ordered
actions/private events before treating numerical parameter changes as new behavior.

**Verified representation:** integer best prices give half-tick midpoints. The
[recorder's momentum](../r3-20261108-005942z-feature-sensitivity/feature_state.py) is
a difference of two such midpoints. Other averaged features can have finer values;
this resolution claim applies to this momentum representation.

**Hypothesis under test:** treating positive normalized OFI as a directional threat
adds protection. Reversal challenges this interpretation; its score alone does not
identify the true market mechanism.

## Worked numerical examples

For possible momentum values `0, .5, 1`, inclusive entry thresholds .25 and .5 both
first fire at .5. On recovery through `.5, 0, -.5`, thresholds .25 and 0 both first
exit at 0. A nominally different quarter-tick setting has not changed this predicate.

For direction, the parent earned 165,590. The best tested forward OFI setting earned
168,122 (+2,532); the reversed control earned 168,526 (+2,936). Forward's positive
delta alone cannot establish the intended sign when reversal earns another 404.

## Supporting and contrary evidence

**Observed results:** [Momentum center](../runs/20261108T012618968344Z-60c748a13ecd/outcome.json),
[entry .25](../runs/20261108T012618967413Z-da200b4b2c7b/outcome.json) and
[exit .25](../runs/20261108T012650130062Z-eb3b9ec5f75d/outcome.json) have identical
action and private-event digests in all five folds. The
[checked sensitivity table](../r3-20261108-005942z-feature-sensitivity/sensitivity.json)
retains those digests; they are not separate confirmations.

[Forward OFI](../runs/20261108T012447266084Z-6868f88517ea/outcome.json) versus
[reversal](../runs/20261108T012550651771Z-4d4edade4d94/outcome.json) supports challenging
the assumed direction. Contrary to declaring reversal proven, it wins four folds
against the parent versus forward's five, and neither clears the full screen.
The control was fixed before measurement, not selected as a new winner afterward.

Equal PnL is also insufficient evidence of equal behavior: the
[visible-depth study](../r3-20261108-005942z-feature-depth/README.md) contains equal-PnL
settings with different execution streams. Conversely, changed actions do not prove
profitability. A delayed condition can have a different activation distribution,
so its comparison is a diagnostic rather than a causal effect estimate.

## Data scope and limits

Round 3 public train `[1095, 3600000000)` microseconds; five expanding scored folds,
fixed joint6 weights and fresh flat accounts. [Parent record](../runs/20261108T011040902208Z-dfcd3b07347d/request.json).
All 90 feature settings reuse exposed market data. Distinct execution paths are
not independent market samples; no significance or transfer claim follows.

## What would change the decision

Revisit effective threshold steps after a change in ticks, feature transformation
or feed precision. Revisit the OFI interpretation through a separately registered,
matched test with risk and activation controls. A failed disabled-control parity
check invalidates attribution of the intervention's gain until corrected. The
method requires suitable controls, not automatic belief in every control's score.
