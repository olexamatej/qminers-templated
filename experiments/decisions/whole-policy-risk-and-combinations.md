# Judge whole-policy risk and test combinations explicitly

Decision: **adopt joint PnL/risk/consistency evaluation; reject adding separate feature gains as a combined forecast**.
Recorded 2026-11-08 by LufyCZ / gpt-6.1-sol / xhigh (session attribution).

## Claim and mechanism

Compare account PnL, penalties, sampled drawdown, paired folds and concentration
against the same exact parent. A larger aggregate score can conceal worse exposure
or dependence on one move. Two gates share orders, inventory and capacity; changing
one can alter future matching and when the other acts. Their isolated gains do not
determine the combined result. See the [matching/accounting engine](../../simulator/simulator.py)
and [opening/closing quantity decision](opening-and-closing-quantity.md).

**Verified mechanics:** the account, order book and capacity are shared across
gates. **Hypothesis requiring a new test:** combining individually helpful gates
produces a useful whole-policy gain. No combined-policy outcome was measured here.

## Worked risk and overlap examples

The [parent](../runs/20261108T011040902208Z-dfcd3b07347d/outcome.json) has 165,590 PnL,
500 penalty and maximum sampled fold drawdown 6,598. The predeclared 2% gain floor
is `165590 * .02 = 3311.8`.

| Measured policy | PnL | Gain | Penalty | Max sampled fold DD | Outcome |
| --- | ---: | ---: | ---: | ---: | --- |
| Momentum, slower exit | 168,724 | 3,134 | 550 | 6,488 | Misses gain floor and increases penalty |
| Microprice, strict entry | 168,647 | 3,057 | 500 | 6,568 | Within these risk limits; misses gain floor |

For concentration, the depth/pull gain of 2,500 has paired deltas
`[2444, 0, 0, 56, 0]`: 97.76% of the gain is in one fold and only two folds improve.
The headline alone does not convey that dependence.

Illustrative overlap, not a measured combination: a policy earns 100 and includes
one losing fill worth -10. If either gate suppresses that same fill, each alone
can earn 110. Applying both removes it once, yielding 110 in this simplified
example, not 120. Actual interaction can be more complex because fills and inventory
change; no combined improvement was measured in this study.

## Supporting and contrary evidence

**Observed results:** Sources for the measured table: [momentum](../runs/20261108T012650251666Z-3c868a3b9fec/outcome.json)
and [microprice](../runs/20261108T012336385080Z-c3e4c42c74b6/outcome.json).
The concentration example uses [depth/pull](../runs/20261108T011851237106Z-c2e7b0df5552/outcome.json)
and the parent fold scores. All settings and failures are retained in the
[study](../r3-20261108-005942z-feature-sensitivity/README.md).

Failure of a work screen is not evidence that a mechanism has no value:
[200ms flow](../runs/20261108T011109332145Z-9be4dcd707c9/outcome.json) gained 2,469 in
all five folds with unchanged penalty and lower sampled drawdown, but still missed
2%. The screen is a declared development filter, not a universal economic law or a
significance test. Preserve such alternatives without calling them proven successors.

## Data scope and limits

Round 3 public train `[1095, 3600000000)` microseconds; five expanding scored windows
with reset accounts, fixed historical joint6 weights and common engine settings.
These sums are not one continuous full-tape PnL. All 92 configurations use exposed
development data; none passed the complete gain/risk/control screen. Maximum sampled
fold drawdown does not capture every intrasecond loss, and grid selection supplies
no independent/private confirmation. No strategy promotion follows from this record.

## What would change the decision

A combined strategy needs its own registered source, execution/risk definition,
matched parent and relevant ablations on authorized data. Evaluate concentration
and downside overlap before relying on diversification. Change acceptance budgets
only before a new study, with explicit justification; do not lower them after seeing
a near miss. Stable new evidence may justify retaining or adopting a particular
combination, but cannot make arithmetic addition a substitute for testing it.
