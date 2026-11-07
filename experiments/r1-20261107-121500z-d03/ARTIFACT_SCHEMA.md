# D03 timing diagnostic schema

Preparation artifact: `d03-timing-diagnostic-v1`. `analysis.py` exposes pure
functions that produce JSON-compatible dictionaries. This revision defines the
output shape; it contains no tape measurements.

## Event timing

`event_timing_diagnostics(event_times_us)` accepts market-event timestamps in
source row order. It does not sort, deduplicate, read files, or infer timestamps
from the 100 ms D02 as-of grid.

- `event_count`: number of input timestamps.
- `interarrival_us`: count, min, p50, p90, p95, p99 and max of adjacent gaps;
  quantiles use linear interpolation at `(n - 1) * p`.
- `intensity_1s`: counts in fixed 1,000,000 us windows anchored at the first
  timestamp, with half-open `[start_us, end_us)` boundaries. `events_per_second`
  is the count in each one-second bin. Empty bins between the first and last
  event are retained.
- `sub_latency_bursts`: maximal event runs joined by gaps strictly less than
  the frozen 5,000 us engine latency. Singleton events are excluded. The
  summary reports burst count, event count/share, events per burst, and burst
  duration quantiles.
- `long_gaps`: interarrival gaps greater than or equal to the same 5,000 us
  boundary, with count and quantiles.

Timestamps must be nondecreasing in input order. Equal timestamps are retained
and produce a zero interarrival. Empty and single-event inputs are valid.

## Activation timing

Each activation observation has `submitted_us`,
`actual_internal_activation_us`, and optional `public_callback_us`. The helper
derives `required_ready_us = submitted_us + latency_us`; the default latency is
5,000 us. `activation_timing_summary` separates signed internal activation
delta (`actual_internal_activation_us - required_ready_us`) from public
callback delays after both ready time and internal activation time. Missing
public callback timestamps are excluded from callback summaries and counted as
unobserved.

`is_ready_by_market_event(ready_us, market_event_us)` implements the simulator's
boundary rule: a pending action is due before the market row when
`ready_us <= market_event_us`. Thus equality is due and the row is processed
after activation. The public callback follows processing of that row, so its
timestamp must remain a separate observation from the internal activation
timestamp.

## D02 dependency and limits

The contract's expected D02 artifact is a 100 ms as-of grid (`source_time_us`,
missingness, mid/bid/ask, side quantities, depth levels 1–5, cumulative event
OFI, and cumulative market-market signed trade volume). D03 does not treat that
grid as raw event timestamps. The actual immutable D02 artifact and any adapter
to its schema are prerequisites for a later train-only measurement; neither is
present in this preparation. The functions here do not establish measured
interarrival, intensity, activation, callback, or economic results.
