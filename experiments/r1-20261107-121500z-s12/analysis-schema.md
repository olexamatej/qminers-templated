# S12 preparation schema

`analysis.py` consumes a small adapter over the D02 100 ms as-of grid. The
contract names the economic fields but does not define the serialized artifact
or column spelling yet. The D02 artifact remains the source of truth; adapt its
fields to these names after that artifact is delivered.

## Input

Pass a mapping of one-dimensional arrays with these keys:

| Field | Meaning |
| --- | --- |
| `timestamp_us` | Strictly increasing grid time, with every row inside `[8661, 7200000000)` us. |
| `mid` | Mid price as of `timestamp_us`, in ticks; may be non-finite only where missing. |
| `mid_source_us` | Source timestamp for `mid`; must be no later than the grid time when present. |
| `mid_missing` | Boolean mask for unavailable mid values. |
| `market_market_signed_trade_volume_cumulative` | Cumulative signed volume from market-maker/market-taker matches only, continuous across train blocks and not reset at analysis-block boundaries. Positive is aggressive buying (`book_side=ask`); negative is aggressive selling (`book_side=bid`). |
| `market_market_trade_source_us` | Source timestamp for the cumulative value; must be no later than the grid time when present. |
| `market_market_trade_missing` | Boolean mask for unavailable cumulative values. |

The two cumulative-trade fields must already exclude any match where either
participant is a user. S12 never reads raw user trades, sums callback trades,
or adds an execution ledger to the D02 cumulative series. On missing rows the
numeric value is ignored and the source timestamp is ignored. Source times
must be nondecreasing across present observations. The caller must provide the
full train grid once, in row order; validation and reserved-test rows are
rejected.

`blocks` is an ordered sequence of `(name, start_us, end_us)` tuples. The
intervals must partition the locked train range exactly, with half-open
boundaries. The S12 campaign has not supplied sub-block boundaries yet; pass
one train interval until those boundaries are frozen rather than inventing
them.

## Output

The returned mapping contains one row per input grid row, retaining
`timestamp_us` and adding:

| Field | Meaning |
| --- | --- |
| `block_id` | The supplied analysis block for the row. |
| `trade_flow_5s_signed_volume` | `C(t) - C(t - 5000000 us)`, using the last grid row at or before each endpoint. This is the half-open trailing window `(t-5s, t]`. |
| `trade_flow_5s_missing` | True unless both endpoint values and their as-of sources are available by their endpoint times. |
| `trade_flow_5s_start_us` | The exact lower endpoint `t - 5000000 us`. |
| `trade_flow_5s_start_grid_us` / `trade_flow_5s_start_source_us` | Grid and source timestamps used for the lower cumulative value; `-1` when missing. |
| `trade_flow_5s_end_source_us` | Source timestamp used for the upper cumulative value; `-1` when missing. |
| `mid_change_<horizon>` | `mid_asof(t+h) - mid_asof(t)`, in ticks. |
| `mid_change_<horizon>_missing` | True if either mid is unavailable, the as-of source is after its timestamp, or the target would cross its block/train boundary. |
| `mid_change_<horizon>_target_us` | Exact target time `t+h`. |
| `mid_change_<horizon>_source_us` | Source timestamp of the target mid; `-1` when missing. |

Horizons are fixed at 100 ms, 1 s and 5 s. Features use only the current
causal prefix and a past endpoint. Labels use the last grid row no later than
the target timestamp; no source after the target, block end, or locked train
end is accepted. Missing numeric output values are zero and must be ignored
where their corresponding `_missing` mask is true. These are analytical
features and labels only; they do not represent a strategy, trade result or
PnL measurement.

## Verification scope

`test_analysis.py` uses synthetic arrays to check the differencing window,
label alignment, missing warmup, block-edge purge, source-time causality, and
train-boundary rejection. It does not verify D02's eventual serialization or
whether its upstream cumulative artifact excludes user matches; that evidence
is required before S12 measurement.
