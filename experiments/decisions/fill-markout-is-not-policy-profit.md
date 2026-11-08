# Fill markout is not incremental policy profit

Decision: **use fill markout diagnostically; decide policy value with matched full replays**.
Recorded 2026-11-08 by LufyCZ / gpt-6.1-sol / xhigh.

## Generic reasoning

A fill markout measures `side * (future reference price - actual fill price)` at a
chosen horizon. It is a valuation of a selected fill cohort, not the profit difference
between two complete policies. A gate changes which orders fill, their quantity,
subsequent inventory, queue positions and future matching. The rejected fills' actual
counterfactual outcomes are not observed in the gated run.

Consequently, a higher average markout on retained fills does not establish positive
incremental strategy PnL. This distinction follows from the definitions and does not
depend on the Arena generator. The concrete numbers below are one train example,
not a universal forecast model or a significance claim.

## Concrete measured counterexample

[Opening IOC quality experiment](../r3-20261108-020000z-opening-ioc-quality/README.md),
with identical Round 3 train folds, base strategy and simulator settings:

| Policy | Matured opening lots | Raw 1 s markout tick-lots | Average ticks/lot | Total strategy PnL |
| --- | ---: | ---: | ---: | ---: |
| C003 observe-only | 94315 | 80201.5 | .8504 | 217012 |
| Learned opening gate | 92614 | 80988.5 | .8745 | 214544 |

The subset metric improves, but the matched policy loses **2468**. The model's
prequential prediction MSE also worsens relative to a static prior. Nothing in the
improved subset average establishes a profitable predictor or gate.
Original evidence: [observe outcome](../runs/20261108T020212195094Z-dd4a336b4f19/outcome.json),
[learned outcome](../runs/20261108T020320893795Z-91b3e94dc665/outcome.json),
and [verified summary](../r3-20261108-020000z-opening-ioc-quality/summary.json).
Seven matches/188 lots at EOF are unmarked in each policy; missing labels are not
zero-valued fills. Labels overlap and are not independent observations.

A [previous aged-liquidity take experiment](../r3-20261108-011000z-stale-liquidity/README.md)
also had positive +.507 ticks/lot on its additional selected takes, while whole-policy
PnL fell 79. Both examples are exposed development evidence.

## Cost accounting example

Buy at 101, future midpoint 102: the signed fill markout is +1 tick. If the midpoint
at entry was 100.5, the entry half-spread cost of .5 is already in the 101 fill price;
subtracting another .5 from this label counts that cost twice. However an eventual
exit spread, future slippage, fees if applicable, inventory penalties and opportunity
cost are not automatically included by a one-second midpoint label.

The [execution observer definition](../../experiment_tools/execution_observer.py)
uses actual fill prices and states this distinction explicitly. Arena has no fees,
while terminal strategy valuation uses executable opposite-side liquidity rather
than the label's midpoint. Do not mix these valuation conventions.

## Required practice and what would change the decision

Record cohort, actual maker/taker role, opening/closing quantity, horizon, weights,
missing/EOF labels and price reference. Keep diagnostics alongside total paired PnL,
fold consistency, concentration, inventory and penalties. Preserve order-level and
policy controls; do not add markout sums to total PnL or call them causal sleeve profit.

A model and a policy can still improve both metrics; this record does not reject
fill modeling. A new policy needs positive matched forward-only economic evidence.
A label becomes realized trade profit only when its reference is the actual exit and
all relevant costs are included; even then, a changed cohort is not automatically the
counterfactual incremental value of an entire policy.
