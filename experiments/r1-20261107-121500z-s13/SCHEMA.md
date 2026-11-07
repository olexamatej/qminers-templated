# S13 momentum consumer schema

## Input

`prepare_momentum_rows(grid)` consumes a pandas DataFrame projected from the
D02 causal grid. The physical fields are `timestamp_us` and
`source_timestamp_us`; the adapter `project_d02_grid` renames them to the
consumer fields below. It checks the explicit integer/boolean missingness flags
against the nullable bid/ask values, rejects a nonmissing mid when either side
is missing, and does not sort, fill, or alter prices. D02 also provides bid/ask
quantities, five depth levels per side, cumulative event OFI, and cumulative
signed market trade volume; this consumer does not read those fields.

| Column | Meaning | Rule |
| --- | --- | --- |
| `time_us` | D02 `timestamp_us`, in microseconds | Strictly increasing, complete 100 ms lattice, `< 7_200_000_000` |
| `source_time_us` | D02 `source_timestamp_us`, source time for the as-of row | Integer microseconds, at or before `time_us`; may be `-1` before the first market event |
| `mid` | Mid price in ticks | Numeric; missing values remain missing |
| `bid` | Best bid in ticks | Numeric; D02 `bid_missing` must match nullness; needed with `ask` for spread grouping |
| `ask` | Best ask in ticks | Numeric; D02 `ask_missing` must match nullness; needed with `bid` for spread grouping |

The consumer rejects out-of-order, irregular, future-sourced, or suffix
timestamps; it never sorts, interpolates, or fills values. D02's producer schema
and train artifact details are recorded in `handoff.measure.json`.

## Prepared rows

`prepare_momentum_rows` returns one row for each grid timestamp in the train
interval `[8_661, 7_200_000_000)`. It retains these fields:

| Column | Meaning |
| --- | --- |
| `time_us`, `source_time_us`, `mid` | Current causal row and provenance |
| `momentum_1s` | `mid(t) - mid(t - 1_000_000)` using an exact grid lookup |
| `spread_ticks` | Positive integer `ask - bid`; otherwise missing |
| `spread_group` | `spread_1`, `spread_2`, `spread_3plus`, or missing |
| `block_id`, `block_start_us`, `block_end_us` | Fixed absolute blocks B1/B2/B3 |
| `target_100ms`, `target_1s`, `target_5s` | `mid(t + h) - mid(t)`, exact lookup, in ticks |
| `target_<horizon>_in_window` | Whether the target timestamp stays inside train and its fixed 40 minute block |

The blocks are `[0, 2_400_000_000)`, `[2_400_000_000, 4_800_000_000)`, and
`[4_800_000_000, 7_200_000_000)` microseconds. A momentum lookback may use an
earlier causal grid row. A forward target never crosses its block or the train
end. A missing target includes both boundary exclusions and unavailable/missing
mid values; the summary reports those causes separately.

## Summary artifact

`summarize_momentum(prepared_rows)` returns JSON-serializable
`s13.momentum-summary.v1` with three blocks. Each block contains coverage counts
for missing, zero, and nonzero momentum plus missing spread rows. Its nine
`groups` entries cover each spread group × horizon. They report grid rows,
missing/zero/nonzero momentum and target counts, target boundary/data missing
counts, pair counts, signed mean target, Pearson correlation of raw momentum
with target, and their 60 second uncertainty values.

The signed mean is `mean(sign(momentum_1s) * target_h)` over valid nonzero
momentum pairs. Correlation uses all valid pairs, including zero momentum.
Uncertainty is a delete-one non-overlapping 60 second temporal-block jackknife
standard error, with clusters aligned to each 40 minute block. It is `null` if
fewer than three usable clusters remain or any replicate statistic is undefined.
This is a dependence-aware descriptive uncertainty measure, not a significance
claim. No trading PnL is calculated.

## Measurement status

Synthetic tests cover the physical projection, missingness preservation,
causality, and fixed block boundaries. The real input is only the immutable D02
TRAIN grid; no original tape or suffix data is loaded. See `train-analysis.json`
and `handoff.measure.json` for input hashes and measured counts/results.
