# S16 paired signal analysis schema

This is a preparation artifact for DAG node `S16.prepare`. It consumes the
immutable shared D02 causal grid after that artifact is delivered. It does not
read `round1.csv.gz`, run a strategy, or create economic results.

## Input

`analyze_grid(columns)` accepts a row-ordered column mapping. The current
consumer contract uses these canonical columns:

| Column | Meaning |
| --- | --- |
| `time_us` | 100 ms grid timestamp, strictly increasing, within `[8661, 7200000000)` |
| `source_time_us` | Common source timestamp for as-of fields, at or before `time_us`; alternatively, supply `<field>_source_time_us` columns |
| `mid` | As-of midpoint in ticks |
| `bid`, `ask` | As-of touch prices in ticks |
| `bid_qty`, `ask_qty` | As-of touch sizes in lots |
| `event_ofi_cumulative` | Cumulative market event OFI |

The D02 contract also carries bid/ask depth levels 1–5 and cumulative
market-to-market signed trade volume. S16 does not use those values, so the
consumer accepts and ignores extra columns. Missing numeric observations are
NaN. Values with source timestamps after the grid timestamp are rejected; a
finite value must have a finite integer source timestamp. A D02 artifact using
different names should be mapped to this canonical input without reordering
rows. The exact artifact schema and content hash remain a prerequisite for the
later measurement phase.

## Fixed definitions

- Spread groups are exactly 1 tick, exactly 2 ticks, and 3 or more ticks.
  Missing, nonpositive, and noninteger spreads are unassigned and counted.
- Touch imbalance is `(bid_qty - ask_qty) / (bid_qty + ask_qty)`. Missing sizes,
  negative sizes, and zero total size produce a missing signal.
- Event OFI is the cumulative OFI difference from `t - 1 s` to `t`.
- Momentum is `mid(t) - mid(t - 1 s)` in ticks. Reversion is its negative.
- Trailing 60-second volatility is the square root of the sum of squared
  adjacent 100 ms log-mid returns in the trailing 60 seconds. A return is
  omitted if either adjacent midpoint is missing. The window needs at least 300
  valid returns out of 600; no partial first-minute window is used.
- Low/high is assigned using the median of valid trailing-volatility values
  from this train-only input. Values equal to the median are low. This is a
  descriptive threshold fit over the whole train prefix, not evidence that the
  same threshold was available online at every timestamp.
- Labels are forward midpoint changes in ticks at 100 ms, 1 s, and 5 s. The
  grid is regular, so each target is the row exactly `horizon` after `t`; a
  target is missing when the required row is absent or its midpoint source is
  not strictly before the train boundary. No validation or test value can be
  read by this function.
- Within each spread/volatility/horizon cell, all four signal summaries use
  one common complete-case row set. The report includes assigned and paired
  counts, missing counts by signal/label, Pearson correlation, directional
  mean return, and a `small_n` flag for paired `n < 30`.
- Every predeclared spread × volatility × horizon cell is emitted, including
  empty cells. No trading PnL is computed or implied.

The JSON result has `schema_version: 1`, fixed dataset/train metadata,
definitions and counts, followed by 18 records in `groups`. Each group contains
`spread_group`, `volatility_group`, `horizon_us`, `assigned_n`, `paired_n`,
`small_n`, `missing_by_field`, and one metric object per signal. Metric fields
are `paired_n`, `correlation`, `directional_mean_ticks`, and
`nonzero_signal_n`; undefined correlations and empty directional means are
JSON null. The measured report should retain the D02 artifact content hash next
to this result when its schema is finalized.
