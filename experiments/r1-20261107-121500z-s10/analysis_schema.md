# S10 preparation input and output schema

## Input adapter

`analysis.py` consumes `GridExample` values. D02 owns the eventual artifact
format and adapter; its implementation is not present yet, so these names are
the local normalized interface rather than a claim about D02's serialized
column names.

Each example represents one causal 100 ms grid decision time and contains:

| Field | Type | Meaning |
| --- | --- | --- |
| `time_us` | integer | Decision time, in the half-open train interval `[8661, 7200000000)`. Rows arrive in strictly increasing order. |
| `touch_bid_qty`, `touch_ask_qty` | finite non-negative number or null | Best price queue quantities used by S09. Empty sides are zero; unavailable values are null. |
| `bid_qty_by_level`, `ask_qty_by_level` | five-element tuple of finite non-negative number or null | Individual queue quantities at levels 1 through 5, best to worse. |
| `labels[horizon_us]` | `ForwardMove` or null | `move = mid(t+h)-mid(t)` in ticks and the actual `source_time_us` used for the forward target. Missing target/source is null. |

The D02 adapter must preserve its as-of decision feature values and report the
actual target source timestamp. It must not backfill from a later feature row.
The D02 artifact's exact field names and row count remain prerequisites for
measurement.

## Fixed analysis choices

- Train is `[8661, 7200000000)` microseconds only.
- Three chronological 40-minute windows use boundaries `0`, `2400000000`,
  `4800000000`, and `7200000000` microseconds. Eligibility is clipped to the
  locked train interval, so the first window starts at `8661` for observed
  rows. All labels are purged at their containing window's end.
- Horizons are `100000`, `1000000`, and `5000000` microseconds.
- Top-k imbalance is `(sum(bid levels 1..k) - sum(ask levels 1..k)) /
  (sum(bid levels 1..k) + sum(ask levels 1..k))`. Touch uses the separate
  `bid_qty` and `ask_qty` fields. A zero total or any missing quantity in the
  requested levels makes that feature missing.
- The direction score is `sign(imbalance) * move`; zero imbalance scores zero.
  Pearson correlation uses the continuous imbalance and move. For every
  touch/top-k pair, both metrics use identical rows with both features and a
  block-local, non-missing label.
- A label is purged when its actual source time is greater than or equal to
  the containing block end. Missing feature, missing label, and purged label
  counts are reported separately.
- No thresholds, fitting, configuration search, PnL, validation, or suffix
  access are part of this diagnostic.

## Output

`analyze_grid` returns a JSON-serializable object with `schema_version: 1`:

- `scope` records interval, block boundaries, horizons, levels, paired-support
  rule, and purge rule.
- `comparisons` has one record for every block × horizon × depth level,
  including empty groups. Each contains grid, missing, purge, and paired
  counts; touch and top-k `signed_mean_move` and `pearson_r`; and the paired
  difference in signed mean movement (`depth - touch`). Undefined means and
  correlations are `null`.
- `block_uncertainty` has one record per horizon × depth level. It gives the
  equal-weight mean, sample standard deviation, and standard error of the
  available block-level paired differences, plus the number of blocks with a
  defined paired difference. Three blocks are few and may not be independent;
  this summary is descriptive uncertainty, not a significance claim.
