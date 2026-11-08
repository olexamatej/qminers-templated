# Preserve an explicit edge budget when changing quote prices

Decision: **adopt an explicit price/edge check; reject the tested blind wide-spread improvement on joint6**.
Recorded 2026-11-08 by LufyCZ / gpt-6.1-sol / xhigh (session attribution).

## Claim and mechanism

A larger spread creates room to post an inside quote, but does not establish that
paying a more aggressive price has positive marginal account value. Record the
price concession separately from size and from opening/closing quantity. A proposed
price change needs its own calibrated edge and execution test.

**Verified accounting:** increasing a filled buy price by d ticks costs d per lot,
holding quantity and subsequent cash flows fixed. Price-time priority, latency and
matching can also change which orders fill; see the [engine](../../simulator/simulator.py).
**Hypothesis:** part of the observed loss came from paying away useful edge or
selecting worse fills. The experiment does not identify that causal decomposition.

## Worked price example

Illustrative arithmetic, not a measured joint6 event: book 99/103, forecast fair
value 100.8, proposed buy 100. Its model edge is .8 ticks. Improving that quote to
102 stays below ask 103, but the same model edge becomes -1.2 ticks.

If 100 lots fill and later close at 101, buying at 100 earns 100 tick-lots; buying
at 102 loses 100, a 200 tick-lot difference. The forecast need not be correct, and
identical fills/closure are an arithmetic assumption, not a real counterfactual
replay. Being non-crossing alone does not answer the edge question.

## Supporting and contrary evidence

**Observed results:** The tested trigger was a **20ms event-mean spread >=3**, recovery <=2, with positive
parent targets improved by one/two ticks and clamped short of the opposite touch.
The [one-tick center](../runs/20261108T013113993911Z-3c63e5c18028/outcome.json)
lost 11,374. [Two-tick improvement](../runs/20261108T013218210006Z-8803a15f85e4/outcome.json)
lost 17,126 and all five paired folds. Across eight nonzero-improvement settings,
losses ranged from 10,555 to 17,126 ([feature report](../r3-20261108-005942z-feature-spread/README.md)).
[Zero improvement](../runs/20261108T013146031662Z-d59ba44f2c21/outcome.json)
reproduced the parent action/private streams and PnL exactly.

Contrary evidence against a blanket ban on improvement: the
[2s-delayed condition](../runs/20261108T013218681927Z-fb2efb8d7d83/outcome.json)
gained 1,873. It won only one paired fold and was not exposure-matched. This shows
why the condition/response interaction needs investigation; it does not validate
that delayed policy or establish that every wide-spread quoting strategy fails.

## Data scope and limits

Round 3 public train `[1095, 3600000000)` microseconds, five expanding scored folds,
fixed historical joint6 weights and reset accounts. [Parent](../runs/20261108T011040902208Z-dfcd3b07347d/outcome.json):
165,590 PnL, penalty 500, maximum sampled fold drawdown 6,598. This source overrides
target prices after the parent's price selection; it is not every possible fair-value
or fill-conditioned improvement rule. These are exposed train results, not independent
confirmation or evidence that the midpoint forecast equals executable fair value.

## What would change the decision

Reconsider the response if a new registered policy preserves a stated executable
edge budget and beats matched no-improvement and timing controls with acceptable
fold consistency, fill quality and risk. Evaluate opening and closing portions
separately. Changed latency, queue dynamics, inventory value or parent forecasts
can change the appropriate price; the tested one/two-tick constants do not transfer.
