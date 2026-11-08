# Round 3: tape orders that trade only because of us ("bait bot" check)

Descriptive diagnostic on **R3 train only** `[0.001095, 3600)` s (CSV `1021586b…`, first 1,439,836 rows). No validation or
test rows were read. This is not a strategy experiment. Nothing here is promoted, and the numbers are not walk-forward
benchmark results.

| Field | Value |
| --- | --- |
| Who / model / effort | LufyCZ · `claude-opus-5-5` · `xhigh` (from `experiment_tools.attribution`) |
| Date | 2026-11-08 ~01:00–01:15 UTC |
| Question | A rumour says R3 contains a "bot" whose orders do not fill in the tape, but fill once we act. Does it exist, what does it cost us, and can we detect or use it? |
| Engine | native, CLI defaults (5 ms, depth 20, ±100 / 1000, 10 000/s) |

## Answer in short

- **No distinct participant was found.** Sizes, lifetimes and price offsets show no separable signature. The tape does
  contain four populations of orders that trade nothing, or less, without us but fill a quote of ours. Only one of them
  hurts.
- **The damaging one is the stale-level trap** (`results/trap_events.txt`). A market LIMIT order arrives at a price
  where the opposite touch stood up to 50 ms earlier. In the tape it simply rests as a new best quote. Any quote of ours
  left on that vacated level is filled by it.
  - Rate: 17,430 per hour (290/min), 1.22M lots.
  - Markout for a quote left there: −0.95 ticks/lot after 5 ms, −2.44 after 1 s, −1.65 after 5 s.
  - 67% of the vacated levels were eaten by an IOC; 33% were cancelled.
  - 90% of traps arrive ≥ 5 ms after the level empties, so a prompt cancel can avoid most of them.
  - This matches the R2 "never leave stale quotes" rule in [FUTURE_STRATEGIES](../../experiments/FUTURE_STRATEGIES.md).
- **Non-crossing IOCs** (1,939; 32.3/min; R2 had 20.9/min per [jump_tell](../jump_tell_20261108/README.md)):
  - 1,385 sit at or behind their own side's best (spread mostly 1). **No resting order can ever trade with them**: an ask
    at or below the market bid would have crossed on arrival. Their only observable effect is consuming order IDs, which
    hides the far-insert ID-gap tell.
  - 538 sit inside a wider spread (median spread 3). They fill a quote that improves the touch, and they are *good*
    flow: +1.6 ticks/lot after 1 s for the penny probe.
- **IOC residuals** (1,582 sweeps, 745k leftover lots) fill quotes placed behind the touch. Roughly flat to mildly toxic
  (−0.37 ticks/lot after 1 s for the back1 probe).

## What it costs: probe makers and joint6 on train

Each of our fills was classified by what its market counterparty did in the no-us book (`scripts/fills.py`).
Markouts are taken against the no-us market mid, in ticks per lot; positive means we gain.

| Run (continuous train replay) | PnL | Trap fills (lots) | Trap markout 1 s / 30 s | Trap PnL 1 s / 30 s | Hidden-IOC fills (lots) |
| --- | ---: | ---: | --- | --- | --- |
| probe join (size 5, quotes at market touch) | −18,694 | 2,508 | −3.38 / −4.14 | −8.5k / −10.4k | 25 |
| probe penny (+1 tick inside when spread ≥ 2) | −75,972 | 14,362 | −2.34 / −2.75 | −33.5k / −39.5k | 1,831 (+1.58 @1 s, +2.9k) |
| probe back1 (1 tick behind the touch) | −6,820 | 115 | −17.1 / −16.7 | −2.0k / −1.9k | 5 |
| joint6 (R3 baseline, `1d9c33c2…`) | 244,986 | 2,319 | −3.39 / −9.58 | −7.9k / −22.2k | 116 |

- **Pennying is what the trap flow punishes.** Trap volume is 8× the catchable hidden-IOC volume, and the trap fills
  explain 44% of the penny probe's loss. Restricting pennying to wide spreads does not help: at spread ≥ 4, hidden IOCs
  give +3.0 ticks/lot on 1.1k lots, while traps give −7.2 ticks/lot (`results/spread_breakdown.txt`).
- **joint6 loses about 3–9% of its continuous-train PnL to traps** (8k at 1 s, 22k at 30 s).
  - 30% of its trap lots came < 5 ms after the level emptied, so a reactive cancel cannot save them.
  - That fast bucket is also the worst: −8 ticks/lot after 1 s.
  - The reactable remainder is −2.3k at 1 s and −7.8k at 30 s (`results/stale_gap_joint6.txt`).
- **joint6 takes:** hitting market orders that never fill in the tape is still positive overall (+0.30 ticks/lot after
  1 s, against +0.81 for orders that would fill anyway). The exception is very fresh makers (age ≤ 10 ms): 67 fills,
  −1.8 to −2.4 ticks/lot (`results/joint6_breakdown.txt`). Small sample.

## Detection

- **Traps:** watch the market-only touch (`owner == 'market'`). Pull a quote as soon as the market no longer has
  liquidity at its price, or as soon as an IOC eats the queue ahead of it (that precedes 67% of traps). The first
  opposite-side cancel at the level comes ≥ 5 ms before the trap in 96% of cases (`trap_events.txt`). Whether that
  warning is also useful against false alarms is unmeasured.
- **Non-crossing IOCs:** a callback fires after every market row (`simulator/simulator.py:816`). Such an IOC therefore
  shows up as a callback with no visible change and no trades, followed by an ID gap. Deep inserts or cancels outside
  the 20-tick window look the same. Their side is not observable.
  - Equal-weighted, the at-own-best ones are followed by the mid moving against their own side. Even signed, that
    would be a fair-value tell; unsigned, it is only the ID-gap alarm. That alarm was already tested: d2 gave +1.4%
    and was not robust ([gap-pull](../../experiments/r3-20261108-005100z-gap-pull/README.md)).

## Suggested follow-ups (hypotheses, not measured)

1. A stale-level guard for joint6: cancel a passive order once the market leaves its level, or once our order is alone
   at it. Upper bound on train: about 2–8k per hour. Run it as a registered walk-forward experiment against joint6.
2. Keep pennying off, or tie it to a strong signal. Trap toxicity outweighs the hidden-IOC catch.
3. Do not size up on non-crossing IOCs. Treat them as noise that degrades the ID-gap alarm.

## Limits

- One train hour. 30 s markouts are dominated by a few jumps.
- Markouts use the no-us mid and ignore our own impact. Counterparties are classified against the no-us book; the
  with-us book differs after our takes.
- The probes are deliberately simple (5 lots, ±80); they isolate placement, not edge.
- Continuous train replays are diagnostics. They are not comparable to the 5-fold walk-forward benchmark (joint6
  165,590).
- The "bot" source is unverified hearsay. Apart from the non-crossing-IOC rate already on record, no R2/R3 comparison
  was made, because R2 is archived.

## Reproduce

```bash
zcat data/round3.csv.gz | head -n 1439837 > /tmp/r3bait/train.csv          # header + train rows only
uv run python research/r3_bait_orders_20261108/scripts/build.py              # -> /tmp/r3bait/inserts.npz (no-us book)
uv run exchange-simulator --strategy experiments/r2-20261107-211600z-regime-switch/final/regime_ifj_joint6.py \
  --backtest /tmp/r3bait/train.csv --log-dir /tmp/r3bait/joint6_train        # full logs (trades.csv needed)
# probes: copy scripts/probe_mm.py with MODE = join|penny|back1, same command, log dirs /tmp/r3bait/probe_<mode>
uv run python research/r3_bait_orders_20261108/scripts/fills.py /tmp/r3bait/inserts.npz <log-dir>/trades.csv /tmp/r3bait/<tag>_fills.pkl
uv run python research/r3_bait_orders_20261108/scripts/stale_gap.py /tmp/r3bait/inserts.npz /tmp/r3bait/<tag>_fills.pkl
uv run python research/r3_bait_orders_20261108/scripts/{ioc_census,latent,trap_events,joint6_breakdown,spread_breakdown}.py
```

Train CSV SHA-256 `792f2dbf…42f4`; probe source `4753c0a9…6eb9` (MODE line differs per copy). Result JSONs and all
tables are in `results/`.

## Follow-up experiment (2026-11-08)

[r3-20261108-012200z-vacated-level-guard](../../experiments/r3-20261108-012200z-vacated-level-guard/README.md) tested
suggestion 1 on C003 with five-fold expanding walk-forward. **Archived.**

- The vacated-level guard was inert: 50 ms gave −296, 250 ms gave −5,451.
- The never-improve control gave +11,757, but won only 2/5 folds. Its gain came mostly from one jump second (2618 s).
- On C003, trap losses and hidden-IOC profits come from the same in-front quotes. They cancel out, and single jumps
  decide the net.
- Extra tables: `fills_c003.txt`, `fills_vlg_h50.txt`, `fills_vlg_noimp.txt`, `c003_trap_fills.txt`,
  `c003_trace_958.txt`, `pnl_diff_noimp_vs_c003.txt`.
- Per-fold anatomy (exploratory; details in the experiment report):
  - Each fold's delta is one or two jump episodes. Which variant wins one is a coin flip.
  - Before jumps the spread widens to 4+ ticks, and passive quotes churn C003's inventory between ±100. Without
    churn, C003 is positioned with the jump in 15/15 cases; with churn, in 4/10.
  - Scripts: `fold_replay.py`, `fold_diff.py`, `episode.py`, `jumps.py`, `jump_stats.py`, `prechurn.py`,
    `wide_spread.py`.

## Who is "the bot"? Participant-class inventories (exploratory, 2026-11-08)

Every R3 train trade is an IOC taker against a resting LIMIT maker. I treated each order class as one participant
and tracked its inventory, cash and PnL from its own tape fills (`scripts/bot_inventory.py`, `scripts/bot_flow.py`;
`results/bot_inventory.txt`, `results/bot_flow.txt`). PnL is marked at the final mid, in ticks.

| Class | Orders | Lots traded | Inventory range | PnL / lot | Same-second corr with Δmid |
| --- | ---: | ---: | --- | ---: | ---: |
| IOC large (> 60 lots) | 16,530 | 3.83M | −134k … +5k (ends −126k) | **+3.20** | +0.49 |
| IOC small (≤ 60) | 16,769 | 0.41M | −2.5k … +3.8k | −0.02 | +0.24 |
| LIMIT join touch | 299,681 | 2.41M | −4k … +53k | −2.46 | −0.18 |
| LIMIT 1–2 behind | 295,484 | 1.10M | −3k … +52k | −1.78 | −0.43 |
| LIMIT 3–19 behind | 86,396 | 0.37M | −4k … +36k | −7.35 | −0.61 |
| LIMIT improve touch | 4,230 | 0.10M | −1k … +12k | −9.45 | +0.08 |
| LIMIT trap-refill (vacated ≤ 50 ms) | 17,475 | 0.25M | −2k … +8k | −3.50 | +0.17 |
| LIMIT deep ≥ 20 (hidden jump inserts) | 61 | 1.6k | −1.2k … +0.1k | **+118.9** | −0.44 |

- **No inventory-managed bot.** No class has a bounded or mean-reverting inventory: half-lives are 10–50 minutes, and
  the maker classes simply accumulate the opposite of the large-IOC flow. There is no position limit or quote skew to
  read or exploit.
- **The trap-refill orders are not predatory.** They lose 3.5 ticks/lot in the tape, run over by later large IOCs,
  like every other passive class. They are ordinary liquidity re-entering after a level is cleared. They hurt us only
  when our quote is still in front.
- **The only winners** are the large IOCs (+3.2 ticks/lot, net sellers into the hour's 360-tick decline) and the 61
  hidden far inserts (+119 ticks/lot: the new price posted just before a jump).
- **Large-IOC flow has a one-second lead, nothing longer:**
  - correlation with the next second's mid change +0.15, with the next 10 s −0.02;
  - in the 5 s before the 26 jumps, its net flow was on the jump side 14 times and against it 12 times;
  - small IOCs: 11 with, 15 against.
  - Nobody's inventory positions ahead of jumps. Jumps look exogenous, announced only by the hidden far inserts
    (rule 1 of [FUTURE_STRATEGIES](../../experiments/FUTURE_STRATEGIES.md)).
- The one-second lead of large-IOC flow is already what C003's flow features (`f100`, `f1s`) use. A strategy can see
  only executed size per taker ID; the residual size of an IOC is hidden.

Follow-up experiment: [r3-20261108-014200z-spread-position-lock](../../experiments/r3-20261108-014200z-spread-position-lock/README.md).
It froze C003's position while the spread was ≥ 4–5 ticks. **Archived**: −25.6k, against −2.9k for the 10 s-late
placebo. The position had already flipped 2–3 s before the spread blew out.

### Can the two winning classes be used? (exploratory, 2026-11-08)

- **Per-trade markouts** (`class_markouts.py` → `results/class_markouts.txt`, ticks/lot at execution price):

  | Class | 5 ms | 1 s | 10 s | 60 s | To final mid |
  | --- | ---: | ---: | ---: | ---: | ---: |
  | Large IOC (taker) | −0.47 | +0.94 | +0.45 | −0.51 | +3.18 |
  | Hidden deep insert (maker) | +0.91 | −1.57 | +0.04 | −2.73 | +118.5 |

  The large-IOC edge lives about one second. The deep inserts' PnL is trend carry: they are a jump signal, not trades
  worth copying.
- **Following a large IOC 5 ms after seeing it** (`ioc_follow.py` → `results/ioc_follow.txt`):
  - Size is what the strategy can see: the executed lots per `taker_order_id` in `trades`.
  - The follow is an IOC at the opposite touch after +5 ms, marked at the mid.

  | Executed lots | Events/min | Follow @1 s | Follow @10 s | Mid drift @1 s from +5 ms |
  | --- | ---: | ---: | ---: | ---: |
  | < 60 | 267 | −0.26 | −0.34 | +0.42 |
  | 60–149 | 128 | −0.09 | −0.25 | +0.62 |
  | 150–299 | 69 | +0.17 | −0.01 | +0.93 |
  | 300–599 | 38 | +0.50 | −0.25 | +1.33 |
  | ≥ 600 | 20 | **+1.16** | +0.74 | +2.12 |

  For ≥ 300 lots: first half of train +0.61, second half +0.85, median +0.5. Caveats: equal weight per event; 54% of
  the ≥ 600 IOCs sweep several levels, so available size at the new touch is unknown; exit costs about half a spread.
- **Overlap with C003** (`c003_overlap.py` → `results/c003_overlap.txt`):
  - C003 already follows 21% (≥ 300) to 25% (≥ 600) of these events with a same-direction take within 50 ms.
  - Its passive fills against the flow within 1 s after such an IOC are 46.6k unique lots. They earn −0.03 ticks/lot
    after 1 s, against +0.20 for its other passive fills. After ≥ 600-lot IOCs the gap widens at 5–30 s (−0.67 / −1.60).
  - So passive protection is worth little at 1 s. A follow-take overlay on the unfollowed ≥ 300/600 events is the
    testable idea.

### Large-IOC follow and pull on C003 (2026-11-08)

[r3-20261108-015600z-large-ioc-follow](../../experiments/r3-20261108-015600z-large-ioc-follow/README.md):
five-fold walk-forward on C003. **Archived.**

- Results: follow ≥ 600 lots −10.7k, follow sweeps −3.3k, pull 1 s −5.5k, both −15.8k. Placebos: follow 5 s late
  −71.9k; pull 5 s late +13.8k, which is the 2617 s jump again.
- Unlike the earlier variants, the losses are spread over many seconds and are systematic.
- C003 already harvests the large-IOC move with its own forecast takes, at +1.25 ticks/lot by 2 s against +0.75 for
  the follow. The follow crowds those takes out and cancels cheap passive fills.
- The fills the pull removes are profitable at C003's 2–5 s holding horizon.
- New scripts: `ioc_anatomy.py`, `probe_follow.py`, `pnl_windows.py`, `c003_vs_trigger.py`, `follow_trace.py`,
  `follow_cost.py`, `pull_trace.py`.
