# React to large executed IOCs — the behavior, not necessarily a dedicated overlay

Decision: **adopt as a required strategy capability.** A strategy must move toward a large executed market IOC within
about a second and must not fade it. **Reject a dedicated follow/pull overlay on parents that already cover it** — for
example C003 through its flow forecast and forecast takes. Test the overlay only on parents without flow-driven takes.
Recorded 2026-11-08 by LufyCZ / claude-opus-5-5 / xhigh (session attribution).

## Claim and reasoning

- **Mechanism.** Every R3 tape trade is an IOC hitting a resting LIMIT. Large IOCs (> 60 lots) are the only taker
  class with a per-trade edge: +0.94 ticks/lot after 1 s, gone by 60 s. The price keeps moving their way for 1–2 s
  after they execute.
- **Online observability.** A strategy can see them:
  - Sum `Trade.quantity` per `taker_order_id` within one callback to get the executed size; the price range of those
    trades gives the levels swept.
  - `book_side == 'ask'` means an aggressive buy.
  - The unfilled IOC residual is not visible.
- **What it is useful for.** Being on the right side of that 1–2 s drift: taking or keeping the flow-side position,
  and not quoting the opposite side too cheaply.
- **The channel does not matter.** A parent whose forecast reads short-horizon signed flow (C003: `f100`, `f1s`, flow
  features plus forecast IOC takes) already does this. Adding a second, cruder trigger then duplicates it and competes
  with it.

**Verified mechanics:** executed size per taker id is in the `trades` list passed to `on_order_book_change`. Orders
activate 5 ms later. See the [engine](../../simulator/simulator.py) `_execute_taker`.

**Observed (R3 train):** the numbers below.

**Hypothesis:** a parent without flow-driven takes would gain from an explicit follow. That is not measured on a parent
of that kind.

## Worked execution example

R3 train, 1612.546 s:

1. A market buy IOC executed 958 lots across 10098–10100. The market-only book went from 10097/10098 before it to
   10099/10100 five milliseconds later.
2. An explicit 5 ms follow would buy at 10100. The mid was 10102 at +1 s (+2.0 ticks/lot) and 10099.5 at +2 s
   (−0.5), so the edge is short-lived.
3. C003 was short 100. Without any overlay, it bought 91 lots at 10100 after 7.8 ms (its own forecast take, same
   timing as the follow) and 109 lots at 10101 after 278 ms. It was long 100 within half a second.
4. An added follow would only have competed with those orders.

## Supporting and contrary evidence

Analysis lives in [research/r3_bait_orders_20261108](../../research/r3_bait_orders_20261108/README.md).

**Supporting — the behavior has value:**

- Per-trade markouts of large IOCs: −0.47 / +0.94 / +0.45 / −0.51 ticks/lot at 5 ms / 1 s / 10 s / 60 s
  (`results/class_markouts.txt`).
- Follow at the opposite touch 5 ms later, executed ≥ 300 lots (`results/ioc_anatomy_300.txt`):
  - −0.5 at 50–100 ms, break-even at 250 ms, +0.96 at 2 s, +0.09 at 10 s; the same shape in both train halves;
  - stronger for sweeps of 3+ levels and for ≥ 600 lots.
- By executed size (`results/ioc_follow.txt`): < 150 lots negative, ≥ 600 lots +1.16 at 1 s.
- Standalone follow probes over the train hour, including the IOC exit (`results/probe_follow_windows.txt`):
  - ≥ 600 lots, 100-lot size, 2 s hold: +35.8k;
  - ≥ 300-lot sweeps of 3+ levels: +29.1k, positive in all six windows;
  - ≥ 150 lots: −49.8k, so the threshold matters.
- Timing carries the signal: in the
  [walk-forward experiment](../r3-20261108-015600z-large-ioc-follow/README.md), the same follow fired 5 s late lost
  71.9k, against 10.7k on time.

**Contrary — an overlay on C003 does not add:**

- Follow on ≥ 600 lots: −10.7k. Follow on sweeps: −3.3k. Pull of the against-flow side for 1 s: −5.5k. Both
  together: −15.8k. Each won 1/5 folds, and the losses are spread over many seconds, not one jump.
- Why (`results/follow_trace.txt`, `results/follow_cost.txt`, `results/pull_cost.txt`):
  - In the 2 s after ≥ 600 IOCs, C003 already trades 179k flow-side lots, mostly through its own takes, at
    +1.25 ticks/lot by 2 s. The follow's fills earn +0.75.
  - The follow blocks C003's better-timed takes for the 200 ms cooldown and cancels its cheap same-side passive
    quotes (65k → 26k lots).
  - The pulled against-flow fills were profitable at C003's 2–5 s holding horizon (+11.9k by 2 s).

## Data scope and limits

- R3 public train `[1095, 3600000000)` µs only ([locked dataset](../datasets/1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15.json)).
- Thresholds were chosen on the same explored hours; the walk-forward is development evidence only.
- Offline follow numbers are equal-weight per event and marked at the market-only mid. Standalone probes are one
  continuous replay.
- No validation or test data was read. Nothing here authorizes promotion or opening another segment.

## What would change the decision

- **Add an explicit overlay** if a registered, matched test shows a gain on a parent without flow-driven takes, with
  a 5 s-late placebo, or if a parent's own takes stop reacting within about 50 ms.
- **Revisit the capability** if a new round's IOC size distribution, latency or fees change the edge after the 5 ms
  delay. Recompute the decay table first.
