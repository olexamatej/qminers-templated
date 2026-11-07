# D06 causal-grid diagnostic schema

`analysis.py` consumes an iterable of row mappings projected from the immutable
D02 train grid. It performs no tape loading, resampling, forward filling, fitting,
or economic measurement. D02's concrete file serialization is a prerequisite for
the later measure phase; adapt only the file-to-row boundary if its container
differs from this projection.

## Input row

Every mapping has these required fields:

| Field | Type | Meaning |
| --- | --- | --- |
| `grid_time_us` | integer | Grid timestamp in microseconds, in input order. |
| `source_time_us` | integer | Market source timestamp used by the as-of row. Must be `<= grid_time_us`. |
| `missingness` | mapping | Boolean per-feature map below; `true` means missing. |
| `mid`, `bid`, `ask` | finite number or missing | Best prices and midpoint from D02. |
| `bid_qty`, `ask_qty` | finite number or missing | Touch quantities. |
| `bid_depth_1` … `bid_depth_5` | finite number or missing | Bid depth quantity at each of the first five price levels. |
| `ask_depth_1` … `ask_depth_5` | finite number or missing | Ask depth quantity at each of the first five price levels. |
| `event_ofi_cum` | finite number or missing | Cumulative event order-flow imbalance. |
| `market_signed_trade_volume_cum` | finite number or missing | Cumulative signed market-market trade volume. |

The `missingness` mapping has exactly the 17 feature names listed above. Its
flags must agree with the corresponding value (`null` or non-finite means
missing). Rows must be strictly increasing and lie in the locked train interval
`[8661, 7200000000)` us. The source check allows a book reconstructed from the
prefix to supply a source time before the train start, while rejecting future
source times. All feature values are passed through as supplied; no missing
value is filled or inferred.

## Diagnostic definitions

- Simple mid return is `mid(t+h) / mid(t) - 1` for an exact grid timestamp at
  `t+h`, with `h` in `{100000, 1000000, 5000000}` us. No approximate endpoint
  is substituted. Missing target timestamps and missing midpoints are counted.
- A label is purged before target lookup if `t+h` is at or beyond its block end
  or the train end. Its endpoint source must also be strictly before both
  boundaries. Labels never cross a block or the locked train boundary.
- ACF uses exact pairs separated by 1–10 grid steps (100 ms per step), excludes
  pairs across missing labels, centers within each time block, and reports the
  pair count for every lag. Returns overlap; the ACF is descriptive and does not
  imply independent events. No annualization or inferential interval is emitted.
- The three nominal 40-minute buckets are epoch anchored at `0`, `2400000000`,
  `4800000000`, and `7200000000` us. The first usable bucket is clipped to the
  train start `8661` us; the latter two span 40 minutes each. This preserves the
  exact train boundary and avoids reading data outside it.

## Output

`analyze_grid()` returns a JSON-compatible mapping with schema version `1`:

- top-level `train_interval_us`, `grid_interval_us`, `grid_rows`, source rule,
  horizons, return definition, ACF definition, bucket edges and `annualized`;
- top-level `missingness` contains `grid_rows` and per-field missing/observed
  counts and rates;
- `returns[<horizon_us>]` reports label count, mean and population standard
  deviation of simple returns plus within-block pooled ACF;
- `blocks` contains the same missingness and per-horizon summary for each fixed
  time bucket, plus counts for purged, unobserved, missing-mid and zero-base
  labels.

This artifact is a descriptive train diagnostic. It does not produce trading
PnL, select strategies, estimate annualized volatility, or assert that grid
rows are statistically independent.
