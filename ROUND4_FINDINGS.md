# Round 4 public tape: market structure findings

Analysis of `data/round4_public.csv` (6000 s, 2,398,520 events, 1,228,523 inserts,
1,169,997 cancels), replayed through price-time matching: 209,655 trades. Price
drifts 10000 → 9561; the mid ranges over 9188–10024. All prices are in ticks, and
"value" means ticks × lots. These are in-sample statistics from one tape.

## 0. Generator fact behind most of it

Every resting order gets a tape cancel after a lifetime drawn in advance
(lognormal, median 0.29 s, 90% < 1 s, tail to ~30 s). The cancel is issued even when
the order already filled: all 157,515 replay-filled orders get one. The flow does
not react to fills. Orders are placed relative to a hidden price and then live out
their timer, so after the hidden price moves, the old orders go **stale**.

## 1. Calm regime (~65% of time): the default activity

- About 187 limit inserts/s (bids and asks balanced), 8 IOC/s, 187 cancels/s,
  31 trades/s, about 1,150 lots/s.
- New limit orders: 53% at the touch, 36% one tick behind, 7% two behind, <1% inside
  the spread, and practically none crossing.
- Sizes are heavy-tailed (mode 1, median 15, p90 about 180, max 74k). Orders over
  2,000 lots behave like every other order and predict nothing.
- IOCs are 44% at the opposite touch and 46% one tick through, and carry no
  information (5 s markout about 0). Ordinary IOC sizes closely match
  `max(1, round(LogNormal(log 60, 1.4)))` (fitted median 59.98). Informed IOCs share
  the same size distribution, so only their price depth carries information.
- Mid 1 s std 1.25 ticks, spread 1.06, touch queues about 1,000 lots.
- A passive fill at the touch breaks even (about −0.1/lot at 5 s): the half spread
  is lost to fills that come as the whole queue is cleared.

## 2. Turbulent episodes (~32% of time): anomalous but organic

- 34 episodes, median 52 s (9–146 s), 1–8 minutes apart, not tied to jumps.
  Each has a range of 100–320 ticks, built from swings of median 30 ticks over
  about 6 s (about 6 ticks/s).
- **Informed IOCs**, priced ≥2–3 ticks through the opposite touch, go from 4%
  to about 40% of IOCs. Mean signed mid move after them:

  | IOC ticks through | 2 | 3 | 4 | 5 | 6 | 7 |
  |---|---|---|---|---|---|---|
  | move at 5 s | +3.5 | +7.7 | +12.2 | +15.1 | +18.7 | +17.1 |

  Size is irrelevant; the IOC limit price ≈ where the mid is 1–2 s later. In calm
  periods the same IOCs are noise.
- **Lean:** new limit orders on the side the price is heading toward post 2–7 ticks
  behind the touch, while the other side joins at the touch. Lean = mean distance
  behind the touch of new bids minus that of new asks over the last 0.3 s. It has a
  Spearman correlation of −0.48 with the next 0.5 s mid move and −0.25 at 5 s.
- Touch queues fall to about 300 lots, and the spread averages 1.5.
- Returns: 1 s autocorrelation +0.29, variance ratio about 2 at 10 s, negative
  autocorrelation from 10 to 60 s (trend, then partial reversion).
- Resting orders placed 2+ ticks behind the touch fill only during moves and lose
  6–16 ticks/lot at 5 s.

## 3. Jumps (28): scheduled-looking regime breaks

- Each jump is preceded by a **~2 s quiet**: the event rate falls from about
  390/s to about 120/s, the spread widens from 1.05 to about 3.7, and the queues
  thin out.
- 27 of the 28 quiet windows end in a jump of 5–140 ticks (median about 40).
  Direction is a coin flip (14 up, 13 down), and jumps are permanent (no reversion
  over 1–30 s).
- Quiet-window starts are 149–297 s apart (mean 207), consistent with a
  U(150, 300) s gap. Nothing happens within about 150 s of the last jump.
- Mechanics: during the quiet, the first order ≥10 ticks from mid is placed at the
  new level (direction correct 96.6%, distance/jump ratio 0.99). The old touch
  needs another 20–70 ms (median 33 ms) to move halfway. Stale orders resting
  on the old level at signal time + 5 ms total 271k (148k capped at 300 lots;
  114k at 10 ms; 78k at 20 ms).
- **Feed limitation:** the strategy sees only orders within 20 ticks of each best
  price, plus trade prints. The first new-level order of a big jump is usually a
  passive order far behind the stale touch, so it is invisible. The visible
  evidence is the stale side being swept, or the opposite best relocating.

## 4. Bots / participant types

| Type | Signature | Behaviour |
|---|---|---|
| Informed takers | IOC ≥2 ticks through the opposite touch | Predicts the 1–5 s move (table above). The limit price is not visible, only sweep depth |
| Leaning posters | Fresh limit orders 2–7 ticks behind the touch on one side | The same hidden price expressed passively. Fully visible |
| Ladder bot | 3–6 (up to 10) orders exactly **2.000 ms** apart, consecutive prices from 2 to 7 ticks behind the touch; sizes have uniform ±25% jitter around a size set per ladder (about 50 lots, 150–330 while the book is seeded); 11,059 ladders | Fires when volatility is high and the touch queue is thin (median 124 vs 493), on either side, with no directional information. 25–30% of its orders fill, and those fills lose 14 ticks/lot at 5 s |
| 15-lot refill | **1 µs** after an uninformed IOC clears the opposite touch: exactly 15 lots at the same price (~380 times) | Price then reverts about 3 ticks against the IOC over 5 s |
| Stale liquidity | Old-level orders waiting for their timer after a jump | Free value to whoever sweeps first |
| Periodic executor | Same-side 160-lot IOCs exactly **500 ms** apart, 22–58 children (10–30 s), 37 episodes (from ROUND4_GENERATOR.md / ROUND4_STATISTICS.md) | Price drifts its way: start to end mean +15, median +13 ticks; mostly positive in calm episodes. Partial reversion afterwards (about −6 over 5 s). Visible as full 160-lot taker fills on the 500 ms clock |

Exact inter-event gaps of 1, 3, 4, 5 and 10 ms were checked: only the 2 ms ladder
and the 1 µs refill show up.

## 5. Attack points

1. Follow the hidden price in turbulence only (lean + sweep-through + momentum).
   A top-of-book proxy with ±100 lots, 5 ms latency, the spread paid both ways and
   a 5 s hold nets about 8 ticks/lot, about 0.6–0.8M on the tape.
2. Jumps: on quiet detection, pull quotes and flatten (a median 40-tick
   coin flip on 100 lots is ±4,000). Then sweep the stale side as soon as the
   direction becomes visible.
3. Never rest 2+ ticks behind the touch. Quote passively only when calm, and pull
   on signal.
4. Jump clock: no jump within about 150 s of the previous one.

## 6. Strategy: `strategies/pattern_hunter.py` (simple pattern rules only)

(`strategies/regime_hunter.py` was overwritten at 07:08 by another session with a
merged forecast/jump-harvest strategy. The numbers below are for `pattern_hunter.py`.)

The strategy sees only orders within 20 ticks of each best price, plus trade prints,
so IOC limit prices and the far-away first order of a big jump cannot be seen.
What remains attackable:

| Rule | Mechanism |
|---|---|
| Lean follow | ±100 lots in the direction of the lean of new **small (≤20-lot)** orders (half-life 100 ms, clip 10), entry at \|lean\| ≥ 1.2, 5 s hold refreshed by the signal, early exit once the lean fades to −1.0 |
| Ladder filter | Orders 2 ms after the previous one, same side, one tick further out, size within ±25% of the batch size, are removed from the lean, including the ladder's first order after the fact |
| Refill filter | 15-lot orders inserted 1 µs after the previous event (ROUND4_STATISTICS.md §10) are left out of the lean |
| Turbulence gate | Optional (realised mid movement ≥ 2.5 ticks/s or a ladder in the last 5 s); **off** in the final version, because the small-order lean also predicts in calm periods (ROUND4_STATISTICS.md §12) |
| Spread filter | Enter only at a 1-tick spread |
| Jump protocol | 1 s event rate < 250 → flatten and block entries until the rate is back > 330 (no extra wait: IOC flow surges right after the quiet, per ROUND4_STATISTICS.md) |
| Executor ride | After 3 children of the 160-lot / 500 ms executor, hold ±100 lots on its side whenever the lean follow is flat, until a child misses its slot |
| Stale snipe | A new order visible ≥ 8 ticks beyond the quiet's reference touch → IOC into stale orders priced ≥ 3 ticks better than that level (about +2.5k; only about 27k of the theoretical 266k is reachable through the visible feed) |

How the rules added up (full `evaluate.py` replays, no penalty in any of them):

| Step | PnL |
|---|---|
| Lean follow + jump protocol + snipe | 708.5k |
| + ladder filter | 715.9k |
| + early exit on lean fade (−1.0) | 743.0k |
| + spread filter | 745.8k |
| + ladder as turbulence trigger, entry threshold 1.2, exit −0.5 | 803.0k |
| + executor ride | 810.6k |
| + no re-entry wait after the quiet | 818.1k |
| + lean from small orders only (≤20 lots) and refill filter (ROUND4_STATISTICS.md §10, §12) | 835.6k |
| + lean half-life 100 ms, turbulence gate off, exit −1.0 | **870.2k** |

Final: **PnL 870,232**, 3,046 fills, 316k lots traded, about 32 s runtime. By quarter:
225k / 222k / 238k / 186k (every quarter above the 818k version); max drawdown 3k on
the per-second PnL. Neighbouring settings: half-life 70 ms → 839k, threshold 1.1/1.4 →
862k/851k, exit −1.5 → 854k, hold 3/8/12 s → 862k/873k/873k.

**Maxing options.** These are small but consistent gains, off by default. Try them
when squeezing out the last few thousand; otherwise they're probably not worth the
extra turnover or complexity. Measured on the 870k version:

| Option | Setting | PnL | Change | Turnover |
|---|---|---|---|---|
| IOC direction in the score (ROUND4_STATISTICS.md §12) | `W_FLOW = 0.15` | 877.9k | +7.7k; every quarter ≥ base, max drawdown 2.6k | 404k lots (+28%) |
| Same, heavier | `W_FLOW = 0.3` | 878.3k | +8.1k | 483k lots (+53%) |
| Longer hold (response peaks about 5–6 s) | `HOLD_US = 8_000_000` | 873.0k | +2.8k | 311k lots |
| Both | `W_FLOW = 0.15, HOLD_US = 8_000_000` | 878.5k | +8.3k (the gains don't add up) | 403k lots |

Not worth it: `W_FLOW = 0.6` (−22k on the 818k version), a 1 s flow half-life (867k),
a lean cut-off of 10 lots (861k).

Rules tested and rejected:
- Momentum and through-the-touch sweep terms: more turnover, no PnL.
- Lean cut-offs of 10 or 60 lots instead of 20: 833k / 827k vs 836k.
- Tested against the 870k version, from the mechanism sections (ROUND4_STATISTICS.md §11–17):
  - **Regime-dependent entry.** Calm/turbulent labels came from mid movement ≥ 2.5 ticks/s or a
    recent low-size ladder (§14: calm ladders are ~215 lots, turbulent ~45), and the lean decays
    faster in calm periods (§16: 0.32 s vs 2.1 s).
    - Calm-only threshold 1.0/1.3/1.5/2.0: 855k/870k/858k/837k.
    - Calm-only hold 1 s/2 s: 842k/855k.
    - Hot-only threshold 1.0/1.1: 861k/868k.
    - Hot-only hold 8 s: 870.3k.
    - The ladder-size regime beats treating every ladder as turbulent (863k vs 850k at threshold
      1.0), but no split beats one uniform setting.
  - **Previous-return momentum** (§16, coefficient 0.52 in an observable regression): weight
    0.1/0.3 → 851k/821k. The lean already contains it.
  - **Signed cancellations at the touch** (§11, §15: state-dependent hazard, cancellation waves):
    residual correlation with the next 0.2–2 s move is only 0.02–0.05 after the lean (0.33–0.44).
    Not implemented.
  - **No direct strategy use:** §14's extra passive flow is ladder-sized and already outside the
    ≤20-lot lean. §17's exponential refill lifetimes, §18's RNG search, and the dwell/jump laws
    are descriptive.
- Second pass: other ways to put the new statistics to work, on the 870k version:
  - **Execution timing from touch imbalance (§15).** A thin side does tick away: at imbalance
    < −0.6 the bid falls 0.29 and the ask 0.16 ticks within 100 ms, and vice versa. Delaying
    exits up to 0.1–0.5 s while the queues favour waiting: 868k. Exits fire when the lean has
    already turned, so drift runs against the wait. The same for entries (0.1/0.25 s): 852k/850k,
    because waiting gives up the lean's drift.
  - **Reversal fade (§12, §16: the response partly reverses after 10–20 s).** Holding the
    opposite side 5/10 s after a hold that gained ≥ 3 ticks: 850k/849k.
  - **Ladder mode as a side signal (§14).** Signed moves after ladder roots: high-size
    −0.03/−0.00/−0.48 ticks at 1/5/20 s, low-size +0.08/+0.26/+0.32. Nothing.
  - **Imbalance-adjusted entry threshold.** Per-hold diagnostics suggested entries *against*
    the touch imbalance are early and earn more: 8.2 vs 4.7 ticks/lot gross. Threshold
    + w·imbalance with w = 0.1/0.2/0.3/0.5 gave 871.8k/861k/856k/846k. The diagnostic was a
    selection effect, and +1.6k at 0.1 is within noise.
  - **Cancellations as a second hidden-price reading (§11, §15).** Signed cancels, split by
    depth or by displacement since birth, correlate ±0.26–0.32 with the next 0.5–2 s, but the
    residual after the lean is within ±0.05. Placement and cancellation express the same hidden
    price, and the lean already reads it.
  - **Diagnostics worth keeping:**
    - Per-hold gross edge is about 2 ticks/lot in calm and 8–10 in hot periods.
    - Holds with a low-size ladder in the last 5 s earn 9.5 vs 2.3.
    - Holds shorter than 1 s lose (−0.3 to −2.6); holds over 5 s earn 15–33.
    - No subset is negative, so there is nothing to filter out.
- Fading the 15-lot refill: about 0 after the spread in calm markets.
- Passive exits held 0.1–3 s: −8k to −41k.
- Holding through jumps instead of flattening: a coin flip, ±15–20k.
- Executor variants: joining after 2 or 4 children, tolerating 1–3 missed slots, or
  fading the end for 3–6 s were all within ±4k of the plain rule. Part of the
  executor's drift is already captured by the lean follow.
- From ROUND4_STATISTICS.md, not pursued: the calm/turbulent IOC rates (8 vs 12/s)
  are too noisy over a few seconds to beat the volatility + ladder gate, and the
  placement, size, return and jump-size laws describe noise or random direction.

Final-round sensitivities (re-entry block, lean clip, lean half-life, volatility
window) were all within ±1% (784k–811k), so tuning stopped there. All parameters
were chosen on this same tape.

## 7. Statistics-driven extensions (ROUND4_STATISTICS.md)

### Timed jump bet: `strategies/pattern_jump_bet.py` (PnL 943,528)

Now built on the improved `pattern_hunter.py` (small-order lean, refill filter, no
turbulence gate; 870,232 alone). Adding the jump bet gives **943,528** with no penalty.
Quarters: 240k / 255k / 254k / 195k, against 225k / 222k / 238k / 186k without the bet.
Deciding at 2.4 s gives 943k, at 2.6 s 935k; a 100 ms hold gives 930k; 300 lots give
909k (156k penalty). The analysis below was done on the earlier base (818k → 891k).

- **Timing is predictable.** A detector on the visible insert rate (fewer than 25 new
  orders in the trailing 300 ms; normal is about 54, quiet about 16) fires a few hundred
  ms into each quiet. The jump then follows **2.65–2.88 s** later on every clean jump
  (mean about 2.74 s). The 1 s total-event-rate detector was much looser (±0.7 s).
- **Direction is partly predictable, but only late.** In the window from 0.3 s before
  detection to 2.5 s after, more new resting volume on one side matched the jump sign
  20/27 times in the simulator. Windows that end early in the quiet are at chance
  (42–71% over 16 variants). Recent returns, distance from 10000 and the previous jump
  give 41–56%.
- **Sizing.**

  | Bet size | PnL | Penalty |
  |---|---|---|
  | none | 818k | — |
  | **100** (decide at 2.5 s, hold 300 ms after the jump) | **891k** | 0 |
  | 150 | 812k | 87k |
  | 300 | 854k | 89k |
  | 600 | 860k | 94k |
  | 900 | 792k | 98k |

  Going over 100 lots costs a flat 10k/s; the bet is held about 0.3 s per jump. Building
  and unwinding hundreds of lots in the thin quiet book (spread about 4) costs several
  ticks per lot each way. A wrong call costs the whole jump: −86k at 664 s and −54k at
  5633 s with 900 lots. Above 100 lots the expected value is no better and the variance
  is far higher. Deciding at 2.0 s gives 829k; 2.4–2.6 s gives 869–883k.

### Queue size/age quoting: `strategies/pattern_queue_mm.py` (no gain)

- Next mid move predicted out of sample: queue-size imbalance alone 62.8%; size plus
  quantity-weighted mean age 66.7% (an old queue is weaker); 88% when the model is
  ≥0.8 confident. Survival-weighting queues by the lognormal lifetime law adds nothing
  beyond age.
- Monetization fails. Calm quoting on the favoured side gets about 84 extra fills
  (joining the back of a big queue): 886.8–890.9k against 891.3k without it.
  Quoting one tick inside a 2–3 tick spread fills more often but loses: 881–890k.
  A 0.5-tick move cannot pay the spread as a taker.
