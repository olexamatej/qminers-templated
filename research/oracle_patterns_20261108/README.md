# What the Round 3 hindsight oracle teaches a causal strategy

Member / model / effort: LufyCZ / claude-opus-5-5 / high. 2026-11-08.
Question: which patterns behind the PnL-maximizing hindsight schedule
([strategies/round3_hindsight_ioc.py](../../strategies/round3_hindsight_ioc.py),
[report](../../experiments/r3-20261108-024100z-full-hindsight/README.md)) generalize to a causal strategy?

**Scope: train only.** The oracle was replayed on the train prefix (rows < 1,439,836, t < 3600 s) and only
that prefix was analysed. The oracle's full-tape fit is unchanged; validation/test were not read.
Thresholds below were chosen by looking at all of train (including the walk-forward validation windows), so
offline numbers are in-sample descriptions. Only the walk-forward screen in the linked experiment is evidence.

## Reproduce

```bash
mkdir -p logs/oracle_patterns && head -n 1439837 data/snapshots/1021586b*.csv > logs/oracle_patterns/train.csv
uv run exchange-simulator --strategy strategies/round3_hindsight_ioc.py --backtest logs/oracle_patterns/train.csv --log-dir logs/oracle_patterns/oracle_train
uv run exchange-simulator --strategy strategies/hybrid_mm_r3_regime_fv.py --backtest logs/oracle_patterns/train.csv --log-dir logs/oracle_patterns/c003_train
uv run python research/oracle_patterns_20261108/record_c003_pred.py   # C003 forecast per callback
for s in 01_oracle_orders 02_oracle_decomposition 03_jump_episodes 04_jump_shape; do uv run python research/oracle_patterns_20261108/$s.py; done
# then jump_triggers.py, momentum_robust.py, incumbent_at_triggers.py, c003_in_jumps.py, flip_study.py, turn_triggers.py, clone.py
```

Scripts: [load.py](load.py), [01](01_oracle_orders.py)–[04](04_jump_shape.py) (oracle order table, decomposition, jump episodes), [jump_triggers.py](jump_triggers.py),
[momentum_robust.py](momentum_robust.py), [incumbent_at_triggers.py](incumbent_at_triggers.py),
[c003_in_jumps.py](c003_in_jumps.py), [flip_study.py](flip_study.py), [turn_triggers.py](turn_triggers.py),
[clone.py](clone.py).

## Findings

### 1. Where the oracle's train PnL comes from (verified accounting)

Oracle on the train prefix: net **958,708**, penalty 431,329, 2,354 IOCs (all fully filled), 256k lots.

| \|inventory\| | Time | Inventory carry |
| --- | ---: | ---: |
| 500–1000 | 40 s | **1,103,664** |
| exactly 100 | 2,620 s | 590,050 |
| 50–99 | 705 s | −27,922 |

Execution cost vs. the send-time mid: ~264k. **Two-thirds of the carry comes from 68 short ±1000 episodes**
around jumps (median move 12 ticks, max 93). The rest is a ±100 swing trader: 651 flips, median hold 3.3 s,
median swing 6 ticks. 648 of 2,354 IOCs are priced one tick *inside* the current touch, which only fills
because the oracle knows an improving order arrives within the 5 ms latency (pure foresight).

### 2. Jump timing: entered before the move, but most of the move comes later

The oracle enters its ±1000 episodes 0–10 ms before the first tick moves (mid change 10 ms earlier ≈ 0). The
move then unfolds over 100–2000 ms. After the mid has moved 2 ticks in the oracle's direction (median 107 ms),
**72% of the episode move (833 of 1,153 ticks) still remains**.

### 3. Generalizable pattern: clean repricing bursts continue

Trigger: the market mid moved ≥ 3 ticks within 50–100 ms **and the spread is back to 1 tick**. The order lands
5 ms later at the touch and exits by crossing the spread back. Edge after both crossings:

| Trigger | n (train, both sides) | Hold 1 s | Hold 2 s | Per 720 s block (1 s) |
| --- | ---: | ---: | ---: | --- |
| 100 ms ≥ 3, spread 1 | 278 | +2.20 | +2.96 | 3.70 / 2.51 / 1.54 / 2.24 / 1.50 |
| 100 ms ≥ 4, spread 1 | 119 | +3.06 | +3.79 | 4.40 / 3.03 / 3.05 / 2.73 / 3.05 |
| 50 ms ≥ 3, spread 1 | 214 | +2.65 | +3.43 | 4.12 / 2.66 / 1.83 / 3.13 / 2.00 |

Positive in every block and still positive without the 10 best trades. The **spread condition is the key
discriminator**: the same bursts with spread ≥ 2 (a liquidity hole after a sweep) have ≈ 0 or negative edge.
These triggers catch 70–80% of the oracle's jump episodes. The median touch depth at entry is 157 lots.

### 4. …but C003 already trades it

- At the 375 train triggers, C003's inventory already points in the burst direction in 283 cases (median
  aligned inventory +100). It rises to +84 within 50–100 ms, then is reduced to +7 by 2 s.
- Inside the oracle's 68 jump windows (±1 s), C003 earns **+85.6k carry** in 173 s and is positive in 61.
- After bursts C003 is mostly an IOC taker in both directions. Its reducing takes earn +0.88 ticks/lot against
  the mid 2 s later, so the reductions are mostly profitable mean reversion, not early exits.

Walk-forward test ([experiment](../../experiments/r3-20261108-034500z-oracle-momentum-hold/README.md)):
the top-up to ±100 gains +1,457 (+0.67%, t 1.06, noise) because it displaces C003's own takes. Holding the
aligned position against C003's reductions loses: 1 s −11.2k (t −1.71), 2 s −35.5k (t −2.23), hold without
top-up −12.6k (t −1.92).

### 5. Over-band sizing does not generalize

Inside the hindsight-selected jump windows, C003 earns about 8.4 ticks per lot per second. 900 extra lots at
that rate make ~7.5k/s against a 10k/s penalty, before sweep slippage, and causal detection would be worse
than hindsight windows. The best causal jump triggers have P(≥ 8-tick move within 1 s) ≈ 0.2. **Stay within
±100.**

### 6. The oracle's ±100 flips are hindsight turning points

At flips into long, the trailing 1 s mid change, imbalance and 1 s flow are all negative (z −0.4 to −0.6),
while the 100 ms signed volume has already turned positive (z +0.41); the reverse holds into short. As a causal trigger
("1 s move against, fresh 100 ms flow in favour"), it is weak and asymmetric: most cells lose after crossing,
and only the buy side at extreme thresholds is positive, with n < 100 ([turn_triggers.py](turn_triggers.py)).

### 7. Behavior cloning of the oracle position learns persistence, not foresight

A logistic model of the oracle's sign, fitted on [0, 1350 s) and evaluated on the five walk-forward validation
windows, agrees with the oracle 71.5% of the time vs. 66% for C003's forecast. But its IC with future returns
is *lower* (1 s: 0.26 vs 0.33), and its incremental IC over C003's forecast is negative in all five folds (1 s
mean −0.10, 3 s −0.07). The oracle's position correlates with the *past* move because it bought the bottom
earlier. Only its flip decisions carry forward information, and those are the hindsight turning points of #6.
By contrast, a plain OLS model of the 3 s return shows a small positive incremental IC at 10 s (+0.07 mean,
4 of 5 folds). That is a separate, untested lead, not an oracle result.

## Conclusions for strategy design

1. Treat the oracle as a ceiling decomposition, not a label. Most of its edge is over-band sizing plus
   foresight of order arrivals and turning points.
2. The transferable piece (clean-burst continuation, gated on spread = 1) is real but already exploited by C003.
   Check this first when designing a new parent (`incumbent_at_triggers.py`).
3. Do not "hold through the move" against a strategy's own reversal takes: most bursts are not jumps.

## Follow-up: structural screens (2026-11-08, train only)

| Idea | Script | Result |
| --- | --- | --- |
| Capture non-crossing IOCs priced inside the spread (tape does not react to us) | [ioc_capture.py](ioc_capture.py) | Rare (538 on train, 77k lots). Edge about +0.9 at 100 ms, about 0 at 1 s, mixed at 5 s. Improving to meet *crossing* IOCs costs −3 ticks/lot at 1 s. Dead. |
| Deep resting orders that only sweeps reach (resting qty is penalty-free) | [deep_sweep.py](deep_sweep.py) | −2 to −4 ticks/lot at 1 s for depths 1–6 in both halves. Sweeps reaching depth are informed. Dead. |
| Public jump precursors | [jump_precursors.py](jump_precursors.py) | One-sided thin visible depth: 5.4× lift for a ≥6-tick move within 1 s (A and B). Flickering big orders and ID gaps are weaker. |
| Is that depth information new to C003? | [depth_incremental.py](depth_incremental.py) | No. Partial IC after C003's forecast is negative in all 6 windows: C003 already over-weights depth through its queue-imbalance terms. |
| Residual information C003 lacks | [residual_screen.py](residual_screen.py), [residual_fit_final.py](residual_fit_final.py) | Consistent: C003 over-reacts to 1 s flow, follows 100 ms flow too little, and lacks 10–120 s reversion. The correction raises IC in all 6 windows, but the walk-forward loses −23.5k (t −3.22) through extra takes; see [experiment](../../experiments/r3-20261108-043000z-c003-residual-forecast/README.md). |
| Volatile-mode timing | (inline) | C003 is already gated at 94.5% of clean bursts; the oracle's ±100 carry is 409k in gated time vs 152k in calm time. |

Lesson: on Round 3 the binding constraint is how C003 turns a forecast into IOC takes at fixed thresholds,
not forecast quality. Any forecast change alters take counts and must keep execution cost constant.
