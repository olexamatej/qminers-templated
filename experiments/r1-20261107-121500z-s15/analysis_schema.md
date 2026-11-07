# S15 preparation schema

This preparation defines a consumer contract; it does not describe a measured
artifact. No Round 1 tape, cache, or economic suffix was read for this change.

## D02 grid contract already in the execution contract

D02 is expected to produce one 100 ms as-of row with a source timestamp,
missingness, `mid`, `bid`, `ask`, `bid_qty`, `ask_qty`, bid/ask depth at levels
1–5, cumulative event OFI, and cumulative market-market signed trade volume.
Forward labels use 100 ms, 1 s, and 5 s horizons and must have source time
strictly before `7_200_000_000` us. The D02 contract does not yet specify the
serialized artifact's exact field names or include event-level cancellation
and replenishment records.

## Required adapter fields

`analysis.py` consumes grid rows with these names:

| Field | Meaning |
| --- | --- |
| `time_us` | Prediction grid time, in permitted train `[8661, 7200000000)` |
| `source_time_us` | Latest source time used by the current market snapshot; must be `<= time_us` |
| `mid` | Current as-of mid in ticks |
| `bid_qty`, `ask_qty` | Current best bid and ask quantities |
| `forward_mid_100ms`, `forward_mid_1000ms`, `forward_mid_5000ms` | Future mids on the three registered horizons |
| `label_source_100ms_us`, `label_source_1000ms_us`, `label_source_5000ms_us` | Source time for each forward mid; each must be `< 7200000000` |

D02's `missingness` encoding is not specified yet. The adapter must map absent
core values to `None`; the analysis reports explicit row exclusions. No future
backfill is allowed.

The event stream must contain train rows only, retain original CSV row order,
and be built from the prefix-reconstructed book. Event times are nondecreasing
in that retained order. Each record has `event_time_us`, `row_index`,
`operation` (`Insert` or `Cancel`), and `side` (`B` or `A`). The minimum
operation-specific additions are:

| Operation | Required fields | Use |
| --- | --- | --- |
| `Cancel` | `effective_price`, `effective_volume`, and the same-side `best_<bid-or-ask>_before_price` | Count only quantity actually removed at the same-side best price immediately before the event |
| `Insert` | `price`, `lifespan`, `rested_volume`, and the same-side `best_<bid-or-ask>_after_price` | Count only positive volume from a `G` order that actually rests at the same-side best price immediately after the event; `F` is excluded |

`effective_volume` and `rested_volume` are outputs of the D02 book replay, not
future order lifetimes. Do not infer them from a later cancellation. Prefix
rows before `8661` may initialize the book, but must not be passed as economic
feature events. Stop event and label sources before `7200000000` us.

## Features and comparison

For each grid time `t`, `aggregate_near_touch_events` uses the rolling interval
`(t - 100000, t]`. It emits actual touch cancellation and resting-addition
quantities by side. The signed cancellation feature is ask cancellations minus
bid cancellations; the signed replenishment feature is bid additions minus
ask additions. Positive values therefore mean less displayed ask liquidity or
more displayed bid liquidity. The first window is marked incomplete until its
lower bound reaches the train start.

`paired_predictive_comparison` joins rows one-to-one by `time_us` and compares
ordinary least squares on identical targets:

* Baseline: intercept plus touch imbalance `(bid_qty - ask_qty) / (bid_qty + ask_qty)`.
* Augmented: baseline plus signed cancellation and signed replenishment.
* Targets: future mid minus current mid at 100 ms, 1 s, and 5 s.

It uses the first 20% of grid rows as initial history, then 16 contiguous
chronological evaluation blocks (fewer only when there are fewer rows). Each
block fits only on prior rows whose target source is already known at the
block start. It reports paired baseline/augmented MSE, row counts, per-block
loss differences, and the mean block difference with a normal-approximation
95% interval. The interval is descriptive block uncertainty, not a significance
claim. Positive `delta_mse` means the augmented model has lower prediction
error. This diagnostic is a same-row touch-only comparison for S09; it is not
an S09 run or a trading/PnL result.

## Exact prerequisite gap

The currently committed D02 grid expectation has no operation, side-specific
effective cancel quantity, actual rested insert quantity, or pre/post best
price by event. Before this preparation can run, the immutable D02 artifact
must supply the event fields above, or D02 must supply an equivalent causal
100 ms summary containing the four side quantities plus a source-time check.
The actual artifact's field names and missingness encoding must also be mapped
to the adapter fields above. Until then, no result or economic conclusion is
available.
