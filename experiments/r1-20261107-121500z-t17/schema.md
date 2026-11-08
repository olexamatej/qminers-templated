# T17 preparation artifact schema

## No-trade account summary

`analysis.summarize_no_trade_result` returns one JSON-compatible object with
these fields:

| Field | Type | Required value for T17 |
| --- | --- | --- |
| `cash` | number | `0` |
| `inventory` | integer | `0` |
| `pnl` | number | `0` |
| `breach_penalty` | number | `0` |
| `fills` | integer | `0` |
| `traded_volume` | integer | `0` |

The fields come from an actual `SimulationResult`. Preparation uses only a
short synthetic tape; it does not read Round 1 data or produce economic
measurements.

## D02 grid expected by the campaign contract

The shared D02 artifact is not present yet. The logical grid contract is:

- Rows are sampled every 100,000 microseconds at time `t`.
- Each as-of value uses source events with source time `<= t`; source time is
  retained and missingness is explicit. No future backfill is allowed.
- Each row covers mid, best bid and ask, bid and ask quantity, bid and ask
  depth at levels 1 through 5, cumulative event OFI, and cumulative signed
  market-to-market trade volume.
- The expected prediction horizons are 100,000, 1,000,000, and 5,000,000
  microseconds. A label's source time must be strictly less than the train end
  at 7,200,000,000 microseconds.

The contract specifies these logical fields and constraints, but not physical
column names or a serialization format. T17 does not guess those names or read
an interim artifact. A consumer can bind to the immutable D02 artifact after
its owner supplies that artifact and its physical schema.
