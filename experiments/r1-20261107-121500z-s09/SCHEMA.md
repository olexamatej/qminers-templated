# S09.prepare consumer contract

`analysis.py` consumes the D02 causal snapshot artifact, never raw order events.
D02 field names and provenance are still pending; the canonical names below are
local requirements, not a claim that D02 has published this exact schema.
`--columns-json` accepts a JSON object mapping any canonical names to actual names,
for example `{"time_us":"grid_us","source_time_us":"source_us"}`. Unmapped
names keep their canonical spelling. Unknown mapping keys and duplicate mapped
fields are rejected. CSV headers or NPZ array names supply the fields; extra
fields are ignored. NPZ loading disallows pickle.

| Required field | Representation and meaning |
| --- | --- |
| `time_us` | One-dimensional int64 microseconds; unique increasing, contiguous 100ms grid, entirely in `[8661,7200000000)` |
| `source_time_us` | Int64 timestamp of last included market event, `<= time_us`; `-1` only when `missing` is true |
| `mid` | Float ticks, `(best_bid + best_ask)/2`; unavailable values are `nan` |
| `bid_qty` | Float lots, **sum of all orders at the best bid price**, not one order or five-level depth |
| `ask_qty` | Float lots, **sum of all orders at the best ask price** |
| `missing` | Bool or `0/1` (CSV also accepts `true/false`); true when a two-sided causal book is unavailable |

All arrays must align and keep missing rows. Numeric CSV missing values use `nan`;
missing source timestamps use `-1`. Fields use integer microseconds, never floating
seconds. No sorting, deduplication, future backfill, fitting, or threshold tuning
occurs. D02 must reconstruct the book from its market prefix, respecting input row
order/FIFO. S09 cannot establish that reconstruction or dataset identity from these
columns alone. `dataset` in output is the **expected** contract hash; the explicit
`dataset_identity_status` requires upstream provenance.

The reader checks train timestamps before converting economic arrays, rejects raw
CSV headers/gzip, and rejects artifacts containing any non-train row. It does not
scan the source tape, restore a cache, register anything, or run the engine.
Pure functions assume aligned ordered `CausalSeries` inputs; the CLI's reader owns
input validation. Fixtures deliberately also exercise the as-of helper on an
irregular time series.

## Fixed analysis

- Feature: `(bid_qty-ask_qty)/(bid_qty+ask_qty)`. Both sides must have finite,
  strictly positive quantities; unavailable/empty sides are missing.
- Target in ticks: `mid(asof(t+h))-mid(t)`, at `h=100000,1000000,5000000` us.
  As-of means the last grid observation at or before `t+h`. No nearest-neighbor
  look-ahead or interpolation. A missing endpoint stays missing; the helper does
  not search backward for an older nonmissing mid. Requested times past the last
  available grid observation are uncovered, not extrapolated.
- Three fixed wall-clock blocks: `[0,2400000000)`, `[2400000000,4800000000)`,
  `[4800000000,7200000000)` us; first block intersected with train starting at
  8661 us. A requested endpoint `t+h >= block_end` is purged. This also purges
  train-end labels and prevents horizons spanning the descriptive block boundary.
- Signed target is `sign(feature)*target`, including zero feature as zero.
  Pearson correlation uses the continuous feature and target. Zero predictor has
  signed mean zero and MSE `mean(target**2)` on the identical valid sample;
  Pearson correlation with a constant predictor is undefined and reported `null`.
  Imbalance is dimensionless, so no arbitrary fitted tick scale/MSE is introduced.
- For each block and horizon, bootstrap paired samples in fixed, nonoverlapping
  60s wall-clock bins, including empty bins. Draw 40 bins with replacement 2000
  times, seed **20261107**, separately resetting the generator per report row.
  Recompute the ratio of total signed target to total count and Pearson
  correlation; do not average bin means or resample individual rows. Intervals
  are 2.5/97.5 percentiles of finite replicates, with finite replicate and occupied
  bin counts disclosed. Undefined correlations and empty estimates are `null`.
  Empty bins may yield empty replicates, excluded explicitly via those counts.

These are descriptive, unadjusted intervals across multiple horizons/blocks and
related campaign signals. They do not establish a trading edge or independent
sample count. Partial fixture/artifact coverage is disclosed through grid counts,
uncovered labels, and occupied bootstrap bins; later measurement needs the full
D02 train artifact, not a partial artifact used as equivalent evidence.

## CLI and output

For a later, separately authorized S09.measure phase (not executed in prepare):

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
/home/dev/projects/personal/qminers-templated/.venv/bin/python \
experiments/r1-20261107-121500z-s09/analysis.py \
  --input /absolute/path/to/D02-train-causal.npz \
  --columns-json /absolute/path/to/approved-column-map.json \
  --output experiments/r1-20261107-121500z-s09/analysis-UNIQUE.json
```

Omit `--columns-json` for canonical fields. Output is created exclusively; existing
files are never overwritten. JSON schema version 1 contains expected dataset,
train interval, definitions, input absolute path/SHA-256 and supplied column map,
and `rows`: exactly nine entries ordered block then horizon. Each row contains:
block boundaries/horizon, `grid_count`, `sample_count`, `missing_feature_count`,
`purged_count`, `uncovered_count`, `missing_endpoint_count`, imbalance sign counts,
`signed_target_mean`, `correlation`, `target_mean`, `zero_predictor`, and bootstrap
method/settings/occupancy plus two CI objects with `lower`, `upper`,
`valid_resamples`. Diagnostic exclusion counts can overlap feature missingness;
they are not a mutually exclusive partition. Nonfinite JSON values become null
for estimates; invalid JSON NaN output is forbidden. No PnL or tracker runs exist.

Before measurement, coordinator must supply the D02 train artifact and small
provenance record: path/hash, exact schema/map, canonical dataset hash and locked
train interval, 100ms grid origin/coverage, timestamp/missingness semantics,
verified prefix/FIFO reconstruction and suffix-invariance evidence, and source
commit. Then authorize S09.measure explicitly. First next test: check this reader
against that published schema and a small controlled D02-generated fixture before
any round-data analysis. Keep engine/runner unchanged at 5ms/FIFO/fees0/public20,
account `flat-cold-start-market-history-eof-drain-v1`.
