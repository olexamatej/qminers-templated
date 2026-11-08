# Choose the action using edge after latency and execution cost

Decision: **adopt the action-selection process; investigate each trading response separately**.
Recorded 2026-11-08 by LufyCZ / gpt-6.1-sol / xhigh (session attribution).

## Claim and reasoning

A directional feature can be useful for controlling exposure while being too weak to
pay for an aggressive entry and exit. Evaluate the proposed action's executable
prices, latency, size and inventory consequences before choosing it. A positive
midpoint forecast alone does not establish profitable alpha-taking. Necessary
unwinds can still be worthwhile despite negative price markout because they reduce
inventory risk or penalty; this decision does not disable risk exits.

**Verified mechanics:** orders activate after 5 ms, matches execute at resting maker
prices, and this simulator charges no fees. See the [engine](../../simulator/simulator.py).
**Hypothesis:** weak information may be more valuable as an opening-capacity gate
than as an IOC trigger. That is a response to test, not a universal policy.

## Worked execution example

Illustrative arithmetic, not a measured tape episode: at entry activation the book
is 100/101, midpoint 100.5. A one-lot aggressive buy pays 101. At exit activation
the book is 100/102, midpoint 101, and an aggressive sell receives 100. The midpoint
rose by 0.5 ticks, but cash PnL is `100 - 101 = -1` tick with zero final inventory.
Predicting direction correctly did not cover the two executable prices.

## Supporting and contrary evidence

**Observed results:** The [pressure diagnostic](../r3-20261108-003623z-pressure-lifecycle/analysis/result.json)
has 10,093 valid pressure-entry labels: mean signed drift after latency was +0.1611
ticks, while its one-lot crossing proxy averaged -1.1562 ticks. The proxy submits no
orders and is not strategy PnL. The actual [100ms opening-cap policy](../runs/20261108T011040900887Z-b60fc4e97a3f/outcome.json)
gained 1,345 against the same joint6 parent, without an IOC change.

Contrary to treating every exposure gate as beneficial, the [50ms flow gate](../runs/20261108T011109317375Z-f7e41684ca3c/outcome.json)
lost 142. A negative average crossing proxy also cannot reject every conditional
IOC or another horizon; it does not isolate the parent's existing taking policy.
The diagnostic omits our orders' impact, and its neutral controls are reused.

## Data scope and limits

Round 3 public train `[1095, 3600000000)` microseconds; [locked dataset](../datasets/1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15.json).
Policy results are five expanding scored windows with fresh flat accounts and
fixed historical joint6 weights, against [parent PnL 165,590](../runs/20261108T011040902208Z-dfcd3b07347d/outcome.json).
These are explored development observations. They supply no independent confirmation,
transferable threshold, or authorization to promote or open another segment.

## What would change the decision

Change the chosen trading response if a registered, matched strategy test shows
that conditional executable edge after latency covers its costs and risk, across
folds and controls. Recompute the hurdle when spread, fees, latency, size or inventory
cost changes. That can favor taking; it does not remove the need to price the action.
