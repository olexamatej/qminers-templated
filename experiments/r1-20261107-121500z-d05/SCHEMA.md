# D05 preparation schema

## Input

`analysis.py` consumes an ordered stream of `BookSnapshot` values. `time_us` is
the time at which the state becomes effective for this analysis. For a D02
100 ms grid adapter, use the grid timestamp; retain D02's `source_time_us`
separately for provenance. Do not backfill from a later source row.

Each snapshot has:

- `time_us`: integer timestamp in microseconds, nondecreasing, in the train
  stream. Rows at or after the exclusive `end_us` are rejected.
- `bids`, `asks`: iterables of `BookOrder(price, quantity, is_own)`. Supply one
  entry per resting order from a reconstructed book. `price` is integer ticks;
  `quantity` is a positive integer number of lots. `is_own` is true only for an
  order owned by the simulated user. Repeated prices are expected and are
  aggregated by the analyzer.
- `missing`: true only when the row has no usable source book. Empty `bids` or
  `asks` with `missing=False` mean an observed empty side, not missing data.

The D02 contract promises a 100 ms causal grid with `source_time_us`,
missingness, `mid`, `bid`, `ask`, `bid_qty`, `ask_qty`, depth levels 1–5,
cumulative event OFI, and cumulative signed market trade volume. Those scalar
fields alone do not identify every price inside the 20 tick window or separate
own size at each price. The adapter therefore needs the full reconstructed
price/order view from D02's immutable artifact (or its reconstruction output)
to populate `bids` and `asks`; do not infer full-book or public20 depth from
the five scalar depth values. If the eventual artifact exposes only the grid
scalars, full versus public20 and per-price ownership remain unavailable.

Pass only prefix/train snapshots. A prefix state at or before `start_us` is
carried forward and clipped to the train start. The final supplied state is
held only until `end_us`, so its duration is clipped to the exclusive train
end. Never pass validation/test rows. If the first usable snapshot is later
than `start_us`, that leading period is reported as unobserved.

## Output

`analyze_snapshots(snapshots, start_us, end_us)` returns a JSON-compatible
mapping with schema version 1:

- `window`: start, exclusive end, and duration in microseconds.
- `coverage`: covered, missing-source, and unobserved durations; empty bid,
  empty ask, and both-empty durations; two-sided spread duration; and locked or
  crossed duration.
- `mean_spread_ticks`: time-weighted best-ask minus best-bid, averaged only
  over `spread_denominator_us` (the two-sided duration). A negative spread is
  preserved and included in `locked_or_crossed_us`.
- `full` and `public20`: per-side time-weighted total, own, and external depth;
  the same fields for the five best aggregated price levels; touch queue fields
  at the best aggregated level; and average quantity by integer price key.

All depth and queue averages divide by `covered_us`; empty sides therefore
contribute zero, while missing/unobserved periods do not. Price-level maps omit
prices absent for the entire covered period, which is equivalent to zero.
`public20` excludes levels at a distance of exactly 20 ticks from that side's
best price and excludes farther levels. The best five count price levels, not
ticks. The full view includes all levels in the supplied reconstructed book.

## Verification fixtures

`tests/test_analysis.py` uses only synthetic snapshots. Unequal event intervals
verify time weighting; additional cases cover same-price aggregation, own-size
separation, empty and missing sides, the exclusive 20 tick boundary, prefix and
train-end clipping, level conservation, and invariance when a constant state
is split into smaller intervals. No Round 1 rows are read by these checks.
