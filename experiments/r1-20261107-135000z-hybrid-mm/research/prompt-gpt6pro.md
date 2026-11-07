You are an expert in market microstructure and high-frequency market making. I need ranked, concrete, testable ideas to raise the PnL of a market-making strategy in a replay simulator. Below is everything you need; assume nothing else.

## Simulator (exact semantics, from its source)

- One instrument, integer price ticks, integer lot sizes. Input tape rows: Insert (limit "G" or IOC "F", side, price, volume, order id) or Cancel (order id). 4.41M rows over 12,000 s. The tape is replayed and does NOT react to us.
- Per tape row at time t: (1) activate our pending actions whose ready time <= t, in ready-time order; (2) accrue penalty up to t; (3) process the row: an insert matches as taker against the opposite book (price-time FIFO, at the resting maker's price; our resting orders are matchable by tape takers), the remainder rests if limit; a cancel removes that id if still present; (4) call our strategy with a public snapshot + all trades since the previous callback.
- Our actions (send, cancel, modify) become active 5 ms after we issue them. On activation a new order is rejected if |inventory + side*(our RESTING same-side qty + new qty)| > 1000 (pending, not-yet-active orders are not counted). Otherwise ACCEPTED, then it matches as a taker against MARKET orders only (we never trade with ourselves), remainder rests if limit, IOC remainder cancels. Modify can only reduce size and keeps queue priority. A cancel that finds nothing returns REJECTED.
- Fill notifications to us are synchronous during matching; orders we send inside that callback are still 5 ms delayed.
- Public snapshot: every individual resting order within 20 ticks of the best on each side, in FIFO order, with owner (market/user), quantity and order id (market ids increase over time). Trades carry price, quantity, aggressor side, taker/maker order ids and owners.
- Because the tape is non-reactive: if our resting order absorbs an aggressive tape order, the tape orders queued behind us that it would have filled are not filled; if their real-life history ended in that fill, no cancel row ever removes them ("ghost" liquidity). Tape cancels of orders we already consumed are no-ops.
- Risk/score: penalty 10,000 per second for the exact time |inventory| > 100 (size-independent; accrued between event/activation timestamps). PnL = cash + terminal inventory valued by sweeping opposite-side market liquidity (excluding our orders) − penalty. No fees. Final inventory is not auto-closed.
- Submission limits: one Python file, 1 CPU, 2 GB RAM, 15 min for a tape of this size, numpy/pandas/scipy/sklearn allowed, no file/network access. Pure-Python per-callback cost matters (~4.4M callbacks; we currently use ~80 s).

## Market facts (public tape)

Spread is 1 tick 93% of the time, 2 ticks ~7%. Aggressive volume ~1,125 lots/s in ~7.9 trade events/s (median 60 lots, p90 ~350, p99 ~1,200). Median touch queue ~900 lots in ~16 orders; market limit orders live ~0.5 s (heavy cancel churn). ~2.6 mid changes/s, nearly all half-tick. Price wanders ~100 ticks over 3h20m (no stable trend).

## Current strategy (≈567k on the public tape)

1. Maker core: each side quotes its full penalty-free capacity, 100 − side*inventory lots (100/100 when flat, 0/200 at +100), up to 5 orders per side. Quotes stay put so they age to the queue front; a replacement is sent in the same callback as the cancel it replaces (both race for 5 ms; rare overfill is unwound by IOC). Inventory sits at ±100 about half the time; the inventory-reducing side carries ~80% of volume.
2. Forecast: linear model of the market-only mid 1 s ahead (measured from t+5 ms), 25 features: touch queue-size imbalance (+cubic, ×spread>1), level-2 imbalance, ORDER-COUNT imbalance at the touch (strongest), signed aggressive flow over 100 ms/300 ms/1 s/3 s/10 s, aggressive volume 1 s, mid change over 100 ms/300 ms/1 s/10 s/60 s, time since last mid change and its direction. Out-of-sample R² ≈ 0.16, stable across five 40-minute folds.
3. Quoting: fair = mid + static imbalance tilt + 0.45·pred + 0.4·pred³; buy price = min(ask−1, bid+1, floor(fair − edge)), sell symmetric; edge 0.2 on the inventory-increasing side, 0.1 on the reducing side (spread 1), 0.5 at spread ≥ 2. Effect: when the forecast turns against a side, that quote moves ONE TICK BEHIND the touch instead of being cancelled, so it joins the next level's queue early, before that level becomes the touch. This "anticipatory queueing" is where nearly all of our gain over a plain touch maker comes from.

## Measured results (5-fold chronological CV, cold start per fold)

Plain touch maker 422k; queue-aware full-band maker 455k; ours 568k (wins every fold). The public leaderboard leader has ~650k on the same tape; final ranking is on a private tape of the same market.

Tried and FAILED (measured): cancelling the threatened side instead of stepping back (−1 to −19%); IOC or marketable-limit taking on the forecast at any threshold (≤ +2%, 0 with the current forecast); reduce-only taking at the inventory limit; inventory price skew; stepping back when our order is deep in the queue (−4 to −20%); keeping a near-front touch order while the rest steps back (−5 to −15%); using a fill-conditional markout model as the step-back rule (−20%: it ranks toxic fills well but loses the anticipatory-queueing benefit); 2 s/5 s forecast horizons or blends; separate forecast weights per side or per spread; order size/count variants; turning off the same-callback replacement (−5%); gradient-boosted trees (worse than linear OOS).

## What I want from you

Propose up to 8 NOT-YET-TRIED ideas most likely to add ≥ 5–10% PnL in THIS engine. Prioritize mechanisms that exploit the exact semantics above (5 ms activation ordering, FIFO, non-reactive tape and ghost liquidity, resting-vs-pending counting in the 1,000 limit, time-based penalty, terminal valuation, visible order ids and per-order queue), or better ways to convert the forecast into queue position. For each: the mechanism, why it should work here specifically, expected magnitude, main risk (including overfitting to one public tape), and a concrete implementation sketch with parameters to sweep. Rank by expected value per hour of work (I have ~1.5 hours). Also say what you think a ~650k strategy on this tape is most likely doing differently. Skip generic market-making advice.
