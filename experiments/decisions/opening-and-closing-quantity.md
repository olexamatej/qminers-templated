# Separate opening and closing quantity before judging an order

Decision: **adopt the accounting distinction; investigate policies separately**.
Recorded 2026-11-08 by LufyCZ / gpt-6.1-sol / xhigh (session attribution).

## What is generically true

For net inventory I, a fill of q positive lots in direction s (+1 buy, -1 sell)
has closing quantity `min(q, max(0, -s*I))`; the remainder opens exposure in the fill's
direction. Recompute this from inventory **immediately before each actual match**.
An order's submission label is an intention, not a permanent property of its fills.

Examples:

| Inventory before fill | Fill | Closing | Opening | Inventory afterward |
| --- | --- | ---: | ---: | ---: |
| -100 | buy 200 | 100 | 100 long | +100 |
| +60 | sell 100 | 60 | 40 short | -40 |
| +60 | buy 25 | 0 | 25 long | +85 |

This is an accounting identity, not a claim about the market generator. A predictor
or risk rule intended to judge **new exposure** must not silently treat the closing
and opening portions of one order as the same economic action. Existing quotes and
pending cancellations also reserve quantity. With I=-100 and 70 buy lots still live,
only 30 additional buy lots can be reserved as closing-only; sending a cancel does
not free those 70 lots before confirmation. Opposite fills and partial fills can
change the role of later matches, so keep private inventory current exactly once.

## Concrete repository evidence

The [C003 loss trace](../runs/20261108T012858702750Z-0b212cd12d62/folds/3/execution.json)
records a buy of 200 at 9862 at 2616.943940 seconds, changing -100 to +100. The
market-only touch was 9861/9865 and combined forecast support was about +.285 ticks.
The market bid fell to 9771 about 280 ms later. Closing the short and opening the
long were different exposures, despite arriving as one private fill.

[Verified implementation](../../strategies/hybrid_mm_r3_regime_fv.py) updates inventory
from private fill quantity; [focused tests](../../tests/test_reducing_improvement.py)
cover sign symmetry, closing budgets, pending cancels and partial orders. The source
of truth for the competition's FIFO/5 ms behavior is the
[simulator](../../simulator/simulator.py), not the later midpoint chart.

## What the accounting does not prove

Closing is not automatically beneficial, opening is not automatically harmful, and
the trace does not establish a transferable jump warning. Correctly predicting a
future market midpoint is also a different target from predicting the outcome of
an order that actually fills after latency and queue selection.

The [closing-only improvement experiment](../r3-20261108-014000z-reducing-improvement/README.md)
cut sampled drawdown from 9624 to 3494 and retained 99.35% aggregate PnL, but lost
in four of five folds and reduced maker markout from .242 to .157 ticks/lot. It
**failed** the predeclared screen. The [release experiment](../r3-20261108-012300z-inventory-release/README.md)
also shows that lower inventory saturation alone is not sufficient: the 1 s rule
reduced saturation but lost 8.45% PnL without reducing the worst sampled drawdown.

These are repeatedly explored Round 3 train observations, not independent/private
confirmation. Their numerical thresholds and outcomes are not generic findings.

## Consequence and falsification

Record closing and opening lots separately when studying fill quality or sizing
new exposure; compare the resulting whole policy against its exact parent and a
closing-only control. A fill-conditioned markout is a diagnostic, not causal
incremental profit, because changing fills also changes inventory and future trades.

The identity changes if the domain permits separate hedged positions rather than
one net position. The Arena net-position model does not. A proposed opening gate
still needs its own forward-only economic test; this record supplies no gate,
universal threshold or permission to promote one.
