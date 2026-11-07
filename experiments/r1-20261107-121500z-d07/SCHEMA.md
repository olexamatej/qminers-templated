# D07 event-study artifact contract

This is the consumer contract for `analysis.aggregate_event_study`; it does not
claim that the shared D02 artifact has already been produced. The call accepts
iterables of mappings, so a later adapter can load the immutable D02 artifact
without changing the aggregation logic.

## Inputs

### D02 causal grid adapter

Each grid row must expose:

| Field | Type | Meaning |
| --- | --- | --- |
| `grid_time_us` | integer | 100 ms grid timestamp |
| `source_time_us` | integer or null | Timestamp of the market observation represented by this as-of row |
| `is_missing` | boolean | True when this row has no usable midpoint |
| `mid` | finite number or null | Midpoint in integer price ticks; required when `is_missing` is false |

The D02 producer contract also carries bid/ask, top-five bid/ask depth,
cumulative event OFI, and cumulative market-market signed trade volume. D07
does not consume those columns. The adapter must preserve the source timestamp
and missingness flag while mapping the actual D02 field names to the four names
above. Grid times must be strictly increasing; source times must be at or
before their grid time and non-decreasing.

### Per-insert impulse rows

One row represents one aggressive `Insert` that executed market-market volume.
If the insert sweeps several resting orders, sum those matches into one row;
never create one row per fill. The producer must provide:

| Field | Type | Meaning |
| --- | --- | --- |
| `impulse_id` | unique non-empty string | Stable key for this insert, preferably its source row ordinal |
| `event_time_us` | integer | Insert timestamp |
| `aggressor_side` | `buy`/`B`/`1` or `sell`/`A`/`-1` | Aggressive direction |
| `executed_quantity` | positive integer | Total lots matched by this insert |

The 100 ms grid alone cannot preserve insert identity when multiple inserts
fall into one grid interval. When preparing the measurement input, the event
producer must derive these impulse rows from the permitted train stream and
the validated book/match reconstruction, grouping matches by insert. This
preparation phase does not scan the tape.

## Markout and aggregation rules

- Events are retained only in `[8661, 7200000000)` us. For each requested
  horizon, `event_time_us + horizon_us` must be strictly less than
  `7200000000`; equality is purged.
- The pre-event midpoint is the latest usable as-of grid midpoint with
  `grid_time_us <= event_time_us` and `source_time_us < event_time_us`.
- The post midpoint is the latest usable as-of midpoint with
  `grid_time_us <= event_time_us + horizon_us` and
  `event_time_us <= source_time_us <= event_time_us + horizon_us`. Thus a
  source row after the target can never be selected. There is no future
  backfill. Missing rows may fall back to an older usable observation; source
  timestamps and ages are retained on each observation so staleness is
  visible. No stale-age cutoff is imposed here.
- `mid_change = post_mid - pre_mid`. `signed_markout` multiplies this by +1 for
  an aggressive buy and -1 for an aggressive sell; positive means movement in
  the aggressor's direction.
- Event weighting gives each insert one observation regardless of how many
  lots or resting orders it matched. The separate executed-quantity-weighted
  mean gives each matched lot equal weight.
- 60-second blocks align to multiples of 60,000,000 us from time zero. The
  standard error is the sample standard deviation of non-empty block means
  divided by the square root of the number of non-empty blocks. Blocks receive
  equal weight; fewer than two blocks yields `null`.

## Output

The returned mapping has `schema_version`, `train_window_us`,
`impulses_in_train`, `impulses_outside_train_ignored`, and `horizons`. Each
horizon contains:

- `horizon_us`, `eligible_events`, and `excluded_events` counts
  (`boundary_purged`, `missing_pre_mid`, `missing_post_mid`);
- `event_weighted` and `executed_quantity_weighted` summaries, including the
  mean signed markout, sample count or total executed quantity, non-empty
  60-second block count, and block standard error;
- per-block summaries and per-insert observations, including pre/post source
  times, source ages, midpoint changes, signed markouts, and block assignment.

This artifact describes train diagnostics only. It has no strategy PnL and
does not establish predictive or trading value.
