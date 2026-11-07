# Trading-rule audit — 2026-11-07

This audit describes the original 100-lot policy before the follow-up changes.
The original code is preserved in [baseline_market_maker.py](baseline_market_maker.py).
The completed follow-up selected bounded replenishment; see
[all 20 trials and later exploratory checks](rule_audit_results.json) and the
[current strategy section](../README.md#knowledge-base-and-trading-rule-audit-current-strategy).

The current strategy uses the zero-fee spread, legal inside-spread price improvement,
full safe inventory capacity at order creation, and confirmed-cancellation accounting.
It does **not** yet use all observable queue/depth information or refill spare capacity
behind an existing same-side order. Those are testable opportunities, not established
improvements. The user’s ±100 worst-case inventory requirement remains binding even
though the exchange accepts some larger potential positions.

## Evidence inspected

- [Current official arena information](https://arena.qminers.com/dashboard/info),
  read from its publicly served [application bundle](https://arena.qminers.com/assets/index-BAVlSYBv.js),
  SHA256 `938db359bdb17d619145b024d195fa7316b43eee290e1f6723e6d6f641cd30fd`.
  This was a read-only retrieval of public assets, not a login, submission, or
  assertion about the deployed evaluation engine’s identity.
- [Official conduct and technical-rule precedence](https://arena.qminers.com/rules),
  sections 6–8 in the same public bundle.
- [Knowledge-base technical contract](/home/lufy/hackathons/qminers/wiki/wiki/analyses/arena-technical-rules.md),
  [starter-kit evidence](/home/lufy/hackathons/qminers/wiki/wiki/sources/arena-starter-kit-2026.md), and
  [dated public-rule evidence](/home/lufy/hackathons/qminers/wiki/wiki/sources/arena-public-rules-2026.md).
- Current local source: [matching engine](../simulator/simulator.py),
  [CLI limits](../simulator/main.py), and
  [market maker](../strategies/archive/round1/inventory_market_maker.py).

## Verified mechanics and their implications

| Mechanic | Current source | Practical implication |
| --- | --- | --- |
| Price-time priority and maker-price execution | `OrderBook.insert`, `best_opposite_order`, `_execute_taker`, simulator.py:180,247,1134 | An incumbent at a profitable price has queue value. Replacing it loses that priority; price improvement buys priority at a spread cost. |
| LIMIT residual rests; IOC residual cancels | simulator.py:1011,1194 | An order originally priced passively can execute aggressively after latency. LIMIT is not post-only. IOC is useful only when its expected edge covers crossing and latency. |
| Send, cancel, and shrink have 5 ms delay | simulator.py:822,858,877; main.py:17 | Unacknowledged actions still consume capacity. A cancellation can lose to a fill. |
| Ready actions use their readiness timestamps and EOF drains pending actions | simulator.py:790,936 | The README’s next-market-event wording is imprecise about callback time. Do not exploit a guessed tape endpoint or ignore terminal pending fills. The wiki already documents this nuance. |
| Shrinking updates the existing queue entry in place | simulator.py:1082 | `modify_order` can preserve priority when reducing size. It cannot increase size or change price. |
| Public feed contains individual IDs, quantities, owners, and trade ownership | simulator.py:294,1244 | Aggregate all market orders at a price. Queue position can be estimated when visible; exclude own flow from external-flow signals. The 20-tick window is not 20 orders or occupied levels. |
| Own orders cannot match each other | simulator.py:247,1137 | Self-trading cannot produce spread profit. Own quotes can shift the public depth window but do not become valid external fair-value observations. |
| Acceptance limit uses current inventory and resting same-side quantity; soft penalty starts strictly outside ±100 | simulator.py:1261,1290; main.py:18 | The strategy must separately reserve unaccepted same-side exposure. Do not rely on opposite-side fills or on the looser ±1000 rejection threshold. |
| Markout sweeps only market depth, with residual at the final swept/trade price | simulator.py:1334 | PnL already includes terminal liquidation economics; do not subtract the spread again. Own orders cannot manufacture a favorable liquidation mark. |
| Cash changes only by filled quantity times execution price | simulator.py:1179 | There are no fees in this local contract. That favors economical turnover, not unprofitable crossing. |
| Tape actions do not react to our orders | simulator.py:906 | We affect the replay book but not adaptive competitors. Local gains may depend on this simplification. |

## What the current policy leaves unused

1. **Refill safe capacity while preserving existing queue position.** It permits
   only one order per side (`inventory_market_maker.py:35`). Opposite-side fills
   can create free capacity while the incumbent remains. An additional order
   at the same price could use only
   `max(0, 100 - sign * inventory - sum(same_side_remaining))`, retaining old
   orders ahead of it. All unaccepted and cancel-pending orders must remain in
   that sum. Test bounded replenishment against the frozen original policy;
   more filled volume can also increase adverse selection.

2. **Apply near-cap inventory skew instead of a uniform penalty everywhere.**
   The current `SKEW=0` omits the requested incentive to flatten. A thresholded
   inventory term can preserve neutral behavior while making the reducing side
   more attractive near ±100. Report drawdown/inventory time alongside PnL;
   training’s highest-PnL configuration is not automatically the desired risk
   policy. Current size caps alone do not provide price skew.

3. **Use queue and adverse-selection information before adding model complexity.**
   Full order-level visibility makes top-price aggregate depth, queue ahead,
   recent market-only aggressive flow, and short-horizon fill markouts available.
   A simple maker’s fill-conditioned returns can differ from unconditional
   midpoint-momentum predictability. Weak momentum regression therefore does
   not establish that all microstructure signals are useless. Estimate these
   causally on training data; clip extreme signals and retain a no-signal baseline.

4. **Preserve profitable incumbents selectively.** Current code cancels on any
   target-price change. Test small repricing hysteresis only on the favorable
   side; keeping a stale adverse-side quote can be costly. Size shrink is another
   FIFO-preserving tool, but it requires lifecycle changes first: the current
   generic `REJECTED` handler deletes the order, while a rejected modify leaves
   a valid resting order live (`simulator.py:1090`). Existing logic is safe for
   its current send/cancel-only requests; copying it into a modify-enabled
   strategy would release real exposure incorrectly.

5. **Private-callback replenishment is lower priority.** Sending after a fill or
   confirmed cancel can avoid waiting for another public callback, but uses
   stale cached quotes and interacts with pending-action batches. Measure it
   instead of assuming a latency benefit.

## Training-only diagnostic measurement

I wrapped the unchanged callbacks and replayed `logs/strategy-research/fit.csv`
with the official risk configuration. Result: **90,820 PnL**, matching the prior
training result. Counts were 163,803 maker units, 15 taker units, 3,654 accepts,
1,574 cancellations, and 8 rejection updates. The latter are updates, not proof
of risk-limit rejects; stale cancel acknowledgements can reject too.

Across approximately 2,300 seconds and two sides, an occupied same-side order
slot coexisted with strictly positive unused safe capacity for approximately
2,453 side-seconds, or **53.3% of available side-time**. Cancel-pending orders
accounted for only 4.24 side-seconds, about **0.09%**. These event-sampled,
time-weighted diagnostics support prioritizing replenishment over cancel-latency
optimization. They do not estimate its profit before backtesting.

## Current official instructions versus dated wiki/README assumptions

The current information page specifies private-data final scoring, ten submissions
per round, and automatic final selection of the latest successful submission.
The sandbox allows one Python file up to 1 MiB, one CPU, 2 GB RAM, and 15 minutes.
AI assistants are permitted; circumventing the sandbox or manipulating evaluation
is prohibited. Research history must include failed experiments, regular commits
at least every 30 minutes, and no squashing, rebasing, or force-pushing. Its score
uses round-standardized private PnL, weighted 0.8, 1.0, 1.0, and 1.2 in the rendered information-page formula.
Older 10/20/30/40-percent scoreboard label strings remain in the bundle and conflict
with that formula; do not infer the live calculation from those labels.
[Official information and rules](https://arena.qminers.com/dashboard/info),
[conduct and verification](https://arena.qminers.com/rules).

These current disclosures supersede the wiki’s dated statement that these resource
budgets and scoring details were not verified. Local README wording that the upload
helper does not mark a final submission is also incomplete: it does not explicitly
call a final-selection operation, but a successful evaluation can change the
server’s default final selection. No upload was performed during this audit.

## Evaluation boundary

The original 0–3450-second training window remains the only tuning window. Both
later windows have already been inspected, so comparisons there must be described
as **reused holdout checks**, not a new untouched test. Preserve the original
strategy, trial table, and results. The current single tape cannot establish
cross-session or private-round performance. The remote validator and deployed
engine version remain unverified; local source and frontend text are different
kinds of evidence.
