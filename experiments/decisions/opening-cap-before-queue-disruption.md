# Test opening-capacity changes before discretionary queue disruption

Decision: **adopt this comparison as a research default; investigate every production application**.
Recorded 2026-11-08 by LufyCZ / gpt-6.1-sol / xhigh (session attribution).

## Claim and mechanism

For a discretionary signal response, first test limiting additional opening
quantity while preserving the parent's prices, existing queues and necessary
risk handling. Test cancellation as a separate intervention. These actions change
different things: a capacity gate limits future submissions, whereas a pull removes
an already resting order's opportunity to fill and a replacement may rejoin FIFO.

**Verified mechanics:** FIFO priority and 5 ms send/cancel delays are in the
[engine](../../simulator/simulator.py). A requested cancel remains live until
confirmation. **Hypothesis:** retained queue position helps explain some measured
PnL differences. The experiment does not separately identify queue value from
changes in inventory and subsequent matching.

## Worked quantity example

Illustrative sizing: inventory is +30 and a proposed sell is 130 lots. Its first
30 lots close the long; the remaining 100 open a short. With no other reservations,
the tested full opening cap permits a new sell of 30; the half-strength cap permits
`30 + 0.5 * 100 = 80`. Neither calculation requires cancelling an existing quote.

If 20 closing sell lots remain live, only 10 more can be reserved as closing-only;
sending their cancel does not free that reservation immediately. See the separate
[opening/closing accounting decision](opening-and-closing-quantity.md). The measured
[prototype `_side`](../r3-20261108-005942z-feature-sensitivity/strategy.py) inherits
the parent's cancellation-exposure/oversubscription convention and unwind behavior;
this result does not certify strict pending-cancel reservation.

"Purely opening" describes the side at the callback (`sign * inventory >= 0`).
Intervening fills can change its role before cancellation completes. Recompute
opening/closing attribution at each actual match rather than fixing that label.

## Supporting and contrary evidence

**Observed results:** The [flow opening cap](../runs/20261108T011040900887Z-b60fc4e97a3f/outcome.json)
gained 1,345 in all five paired folds. [Additionally pulling purely opening-side
quotes](../runs/20261108T011144121728Z-7b9d311a497e/outcome.json) lost 3,242 and
raised total penalty from 500 to 550. The [full sensitivity study](../r3-20261108-005942z-feature-sensitivity/README.md)
also found pulls worse than capacity-only responses for touch, microprice and OFI.

There is no universal cancellation ban: stronger pulls improved the raw gain for
[visible depth](../runs/20261108T011851237106Z-c2e7b0df5552/outcome.json)
(2,500 versus 1,792 center, but only two positive paired folds) and
[quote age](../runs/20261108T012856402052Z-603afc39cda5/outcome.json)
(1,991 versus 1,746 center). Known stale quotes and mandatory risk cancellations
still need prompt handling; the comparison did not test leaving them live.

## Data scope and limits

Round 3 public train `[1095, 3600000000)` microseconds, five expanding scored folds,
fixed joint6 weights and fresh accounts. [Parent](../runs/20261108T011040902208Z-dfcd3b07347d/outcome.json):
165,590 PnL, 500 penalty, 6,598 maximum sampled fold drawdown. These are selected
results from an exposed 92-case study; none passed its complete screen. No exact
FIFO rank, universal queue premium or transfer to another parent was established.

## What would change the decision

Prefer a stronger response where a new matched ablation shows that pulls or repricing
improve whole-policy PnL and fill quality without worse risk or fold concentration.
Reassess after a change in queue turnover, latency, signal horizon or baseline policy.
Keep immediate stale-quote and risk handling even while testing the gentler default.
