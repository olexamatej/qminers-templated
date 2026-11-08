# Round 4 generator reconstruction

**Result:** several order-generation mechanisms can be reconstructed closely. The
strongest are a half-second, fixed-size execution process and an ordinary IOC size
distribution whose fitted parameters land almost exactly on simple constants.
The full original generator, random seed, and source of the price path remain
unknown. This is a partial reverse engineering result, not a byte-for-byte
reproduction or an independently validated replacement dataset.

This file records the initial structural audit. The subsequent
[distribution and mechanism report](ROUND4_STATISTICS.md) is the current account:
it adds conditional clocks, ladder-scale mixtures, extra passive flow,
state-dependent cancellation fits, latent-price comparisons and a bounded seed search.

## Reproduce the investigation

```bash
uv sync
# Only if data/round4_public.csv does not already exist:
uv run python -m gzip -d data/round4_public.csv.gz
uv run python round4_forensics.py
```

[round4_forensics.py](round4_forensics.py) reads the original tape, detects exact
timing patterns, fits quantities, checks two disjoint time windows in memory, and
replays the complete tape through the existing native simulator with an inactive
strategy. It prints JSON, including every identified periodic episode. It does
not create data copies, simulated tapes, backtest logs, or dashboard entries.
Small embedded assertions check pattern detection and the discrete CDF calculation.

The measurements below refer to the committed
[Round 4 data](data/round4_public.csv.gz), inspected on 2026-11-08:

| Item | Value |
| --- | --- |
| Compressed SHA-256 | `a5417c3cffb0d102c5f04b916dce4197ef395901424ab76f7f7a9599f52e2a11` |
| Decompressed SHA-256 | `61c0b6d149e5e50806f1b09ba17fa69ac3e5d8d2cf884d6f11ce17b833af8a56` |
| Events | 2,398,520 |
| Time range | 0.005934–5999.999361 seconds |
| Limit inserts / IOC inserts | 1,170,078 / 58,445 |
| Cancels | 1,169,997 |
| Insert IDs | Exactly consecutive, 1,000,001–2,228,523 |

## What can be recovered

### 1. Periodic execution: high confidence in the observable rule

There are **37 same-side episodes comprising 1,490 IOC orders**, each of quantity
**160**, spaced **exactly 500,000 microseconds** apart. Episode lengths are 22–58
orders: 10.5–28.5 seconds from first to last order. Intervening unrelated events do
not interrupt a run. Another 66 IOC orders happen to have quantity 160 but are not
part of these runs; quantity alone is not enough to identify the process.

For an identified episode, the following reconstructs every timestamp, side,
quantity, and lifespan exactly:

```python
for k in range(number_of_children):
    emit(time_us=start_us + k * 500_000,
         side=episode_side, volume=160, lifespan="F",
         price=unknown_execution_price_at_that_time)
```

This conditions on observed episode start, side, and length. It does **not** recover
how those parameters were selected or how each price was chosen. The recovered
clock reproduces 1,490 / 1,490 identified timestamps; that is a reconstruction
check, not an out-of-sample forecasting score.

Example: the first episode buys from **71.277231** through **86.277231**, inclusive,
with 31 children. Once three matching children establish a clock, predicting the
next child until the first miss gives 1,379 hits and 37 termination misses across
the identified episodes: **97.39%**. This is a retrospective raw-tape calculation.
The strategy feed exposes trades and resting orders, not the original IOC request
size; partial and unfilled IOCs make live identification harder. Profitability
and latency-aware execution were not tested.

### 2. Ordinary IOC size: a strong candidate for the original sampling code

Remove only the 1,490 periodic children, retaining the 66 isolated 160s. On the
remaining **56,955** IOC quantities, maximum likelihood for a rounded and clamped
lognormal gives:

| Parameter | Fitted | Simple candidate |
| --- | ---: | ---: |
| Mean of underlying log quantity | 4.094014 | `log(60)` = 4.094345 |
| Standard deviation of underlying log quantity | 1.400466 | 1.4 |
| Median before rounding | 59.9802 | 60 |

The candidate sampling expression is:

```python
quantity = max(1, round(rng.lognormal(mean=log(60), sigma=1.4)))
```

Its maximum absolute discrete CDF error is **0.002963**, or 0.296 percentage
points. For positive integer `q`, the model CDF is
`Phi((log(q + 0.5) - log(60)) / 1.4)`; the `q=1` bin includes everything that rounds
to zero. This checks the actual integer distribution rather than treating the
observed log quantities as uncensored Gaussian samples.

The same fixed candidate has CDF errors **0.006260** in seconds 0–3000 and
**0.005103** in seconds 3000–6000. These are stability checks after full-tape
exploration, not untouched holdout tests. They provide good evidence for the
quantity law; they do not identify a random-number implementation or seed.

### 3. Passive ladders: high confidence in the scheduling, incomplete trigger rule

A conservative detector finds **10,662 chains / 42,628 orders**, requiring at least
three orders linked by consecutive steps with:

```python
next_time_us = previous_time_us + 2_000
next_price = previous_price + (-1 if side == "B" else 1)
```

All are resting limit orders on the same side. Chain counts by length are:

| Length | Chains |
| ---: | ---: |
| 3 | 4,590 |
| 4 | 3,052 |
| 5 | 1,543 |
| 6 | 1,421 |
| 7–10 | 56 |

The median quantity is 48. **73.37%** of these chains begin two ticks behind the
same-side touch in the native replay. The first buy ladder starts at 0.026279 with
price 9997 and proceeds down to 9992. Its quantities are
`254, 226, 205, 249, 336, 289`: sizes are not a constant per rung.

This supports a depth-provision or replenishment process that walks outward, often
over the next six price levels. It does not establish whether it checks a target
depth, samples a batch length, reacts to a latent price, or combines these rules.
There are also many two-order chains; they are excluded to keep the detector
conservative. Timestamp repair, interrupted batches, and singleton replenishments
can make the detected population incomplete. The later statistical audit supports
rounded ±25% uniform child jitter around two variable scale populations near
45 and 215; it also examines skipped levels and two-order chains.

### 4. Cancellation depends on more than an independent expiry timer

Every cancellation refers to an earlier limit insertion; none refers to an IOC.
Only 81 limit inserts have no later cancel, all inserted within the final 4.875
seconds. In the native replay **157,515 cancels (13.46%) target orders already
absent from the book**. A reconstruction must preserve these no-op cancellation
rows instead of silently dropping them. This is compatible with schedules created
independently of subsequent fills, or with a transformation from an upstream feed;
it does not uniquely identify either mechanism.

Some cancellations are visibly linked by price rather than age. For example,
three buy orders at 9995 have:

| Insert time | Cancel time | Lifetime |
| ---: | ---: | ---: |
| 0.030279 | 6.182980 | 6.152701 |
| 0.229204 | 6.155196 | 5.925992 |
| 0.301934 | 6.156060 | 5.854126 |

Their different ages converge on the same cancellation window. Other early
ladder prices have different shared windows. Exploratory comparison with replay
midpoints suggests cancellations when a ladder becomes too near or too far from
the current price, with random response delays. A band around 2–8 ticks is a
candidate, **not a recovered threshold**: the replay midpoint is an imperfect
proxy for whatever reference the producer used.

Small limit orders (quantity at most 20) have mean lifetime about 0.428 seconds,
but that average changes materially with placement depth. Simple independent
exponential lifetimes are therefore an inadequate complete reconstruction.
The exact cancellation hazard and trigger reference remain unresolved.

### 5. Serialization and matching constraints

All 2,398,520 timestamps are strictly increasing at microsecond precision. There
are 2,304 gaps of one microsecond, versus 1,026–1,098 for each gap of two through six
microseconds. Together with consecutively assigned insertion IDs, this suggests a
final chronological serialization pass. A plausible timestamp rule is:

```python
time_us = max(round(raw_time_seconds * 1_000_000), previous_time_us + 1)
```

That exact formula is **inferred**, not proven; another collision-avoidance rule
could produce the same fingerprint. It also means exact-grid detectors can miss
events moved by serialization.

**Subsequent correction:** the [joint statistical audit](ROUND4_STATISTICS.md)
identified 710 fixed 15-lot orders one microsecond after an IOC or cancel. The
one-microsecond excess therefore mixes structured event sequences with any
possible serialization effects; it cannot be attributed entirely to collision
repair. The target native queues are already populated in all 710 cases, so an
empty-queue refill interpretation is also unsupported.

In the native replay, **zero** of the 1,170,078 limit inserts cross immediately;
56,234 of the 58,445 IOCs produce at least one fill. This is a strong constraint
for an emulator: blindly sampling limit prices around a noisy midpoint would
produce behavior absent from this tape. Before inserts with both book sides
present, 80.44% of spreads are one tick. These are observations of the replayed
book, not proof that the original producer used the same internal book.

## The smallest plausible generating architecture

The evidence fits a superposition of several event sources, followed by sorting
and ID/timestamp normalization:

```text
unknown reference-price process or transformed market recording
    |
    +-- ordinary passive flow: random sizes and placement, never crossing
    +-- depth ladders: outward one-tick steps on a 2 ms clock
    +-- ordinary IOC flow: rounded LogNormal(log(60), 1.4) quantities
    +-- execution episodes: same-side 160-unit IOCs on a 500 ms clock
    +-- cancellations: order/price state plus random timing
    |
chronological merge -> consecutive insertion IDs -> microsecond serialization
```

This is a candidate architecture rather than proof of separate source-code
modules. It leaves the following necessary inputs unresolved:

- **Reference-price law.** Carrying forward the most recent pre-insert midpoint
  onto a one-second grid gives return lag-one correlation **0.2921**. This is a
  quote proxy: it ignores intervening cancellations and the selected insertion's
  effect until another insertion is observed. Its large jumps and clustered
  movement can mix reference-price variation with liquidity effects. An IID
  Gaussian random walk would miss features of this observable series; a regime
  model could imitate them without establishing the original price law.
- **Arrival intensity.** Ordinary IOC flow averages 9.4925 orders/s. Later
  conditional fits support rates 8/12 by regime and background passive rates
  180/54 outside/inside quiet windows. Exact regime transitions, ladder triggers
  and execution-episode start/end rules remain unidentified.
- **Price placement and passive quantities.** Later selected-tail fits identify
  an effective passive lognormal median 14.28 and log-SD 1.8. Two ladder-scale
  mark populations explain most additional size excess, but exact component
  membership and the source reference used for price placement remain unknown.
- **Cancellation logic, seed, and random draw order.** None is identified, and
  matching marginal distributions cannot recover them uniquely.

For those reasons, this task supplies an executable audit and explicit partial
reconstruction instead of inventing a full synthetic replacement tape. The
subsequent mechanism audit tests shared quote-state proxies, ladder-start hazards
and conditional cancellation models. It narrows the candidates without identifying
the hidden reference uniquely. This work does not establish an advantage on an
unseen/private tape.

## Provenance: what is documented, and what is not

The organizer's [official starter README](https://github.com/QminersOrg/qminers-algo-arena/blob/main/README.md) describes competition rounds as recorded market data, distinguishing them from its synthetic trending starter sample. The same statement is present in this repository's initial commit, `d13139dce`, and in the current [README](README.md). This is a statement of intended provenance; it does not specify whether the released rows are raw exchange events, transformed events, or orders generated around an underlying recorded price series.

The official public repository contains the simulator, explorer, strategies and starter data; its visible tree does not include a Round 4 event generator. Locally, commit `cc15ec1a1` adds `data/round4_public.csv.gz` and labels it a public recording, but supplies neither upstream market identification nor a transformation recipe. The competition [website](https://arena.qminers.com/) did not expose readable data-generation documentation through the public page inspected on 2026-11-08. No authenticated competition access was used.

The supplied gzip header records original basename `round4_public.csv`, a UNIX OS marker, and modification time `2026-11-08 06:02:14 UTC`. These describe packaging and cannot establish when or where the underlying market observations occurred. The compression timestamp is not a market-session timestamp. Source: gzip header of the committed [Round 4 file](data/round4_public.csv.gz), interpreted directly as its four-byte little-endian MTIME and NUL-terminated original filename.

The [CSV parser](simulator/simulator.py) accepts only Insert and Cancel events, converts seconds to integer microseconds, maps `F` to IOC and `G` to resting limit orders, and uses only the order ID for cancellations. Trades are generated by the replay's matching engine; they are not separate CSV records. Consequently, exact reproduction of the CSV format is different from recovery of the unknown process that chose arrival times, prices, sizes and cancellations. Source: `ExchangeSimulator.iter_backtest`, `_process_market_event`, and the official README's exchange description.

**Interpretation rule:** deterministic ladders, regular delays and recognizable size laws support an algorithmic order-flow component. They do not establish whether it was simulated, transformed, or recorded from actual trading algorithms. In particular, they cannot prove that the price process is synthetic. The reconstruction above distinguishes directly measured mechanics, candidate modeling assumptions, and unidentified source data.
