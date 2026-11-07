# D04 causal event analysis schema

## Scope

This is a preparation artifact only. No Round 1 rows were scanned, and no
market measurements or PnL are produced here. The immutable D02 artifact is
not available yet; an adapter from that artifact to `CausalEventRecord` remains
a prerequisite for the D04 measurement.

The D02 grid contract in `research/round1_execution_20261107/CONTRACT.cs.md`
specifies a 100 ms as-of grid (`source_time <= grid_time`) with source time,
missingness, mid/bid/ask, bid/ask quantity, bid/ask depth at levels 1–5,
cumulative event OFI, cumulative market–market signed trade volume, and
100 ms/1 s/5 s horizons whose label source remains before 7,200,000,000 us.
The contract does not define physical column spellings or an order-lifecycle
record API. The grid alone cannot identify order IDs, cancellations, or which
aggressor caused several price-level matches. D04 therefore needs the D02
causal event records in addition to that grid.

## Input records

`analysis.py` exposes `CausalEventRecord`, `MatchRecord`, and
`summarize_causal_events(records, start_us, end_us)`. Pass an iterable with
one event record for each original tape row from the start of available market
history through, but not including, `end_us`. Preserve source row order; do not
sort equal timestamps. Keep the full prefix so the analyzer can reconstruct
active orders across the train start. Do not include any row at or after the
exclusive right edge.

An `Insert` record has:

- `event_index`: original row index, strictly increasing.
- `timestamp_us`: nondecreasing source time in integer microseconds.
- `operation="Insert"`, `order_id`, `side` (`B` or `A`), positive integer
  `volume`, and `order_type` (`G` limit or `F` IOC).
- `matches`: zero or more `MatchRecord(taker_order_id, maker_order_id,
  volume)` rows caused by this Insert. A single aggressor that sweeps several
  makers/prices stays one Insert record with multiple match rows. Each match's
  taker ID must equal the Insert ID.

A `Cancel` record has `operation="Cancel"`, `event_index`, `timestamp_us`,
and `order_id`; `side`, `volume`, `order_type` are `None`, and `matches` is
empty. The analyzer derives side, type, and actual remaining quantity from the
active-order state. This follows the tape contract: cancel rows carry no side
or volume and remove an order by ID. Unknown cancel IDs are ignored by the
engine; D04 reports them separately as `ignored_cancel_count`.

The adapter must associate each match with its causative Insert row, retaining
all individual maker matches. It must not turn each match into another
aggressor count. This module validates active maker quantity, match volume,
timestamp order, row order, and interval boundaries.

## Output

The result is JSON-serializable and contains:

- `by_side_and_order_type[side][type].inserts`: one count and submitted
  `inserted_volume` per Insert, `matched_volume` summed across that order's
  match rows, a submitted-size histogram, and a per-insert matched-volume
  histogram (including zero matches). For `F`, this is also represented in the
  IOC view below.
- `by_side_and_order_type[side][type].cancels`: cancel count and remaining
  quantity removed, plus a histogram of the actual remaining quantity removed.
  It is assigned to the canceled order's original side and type.
- `ioc[side]`: one count per IOC Insert, submitted volume, matched volume, and
  `discarded_volume = inserted_volume - matched_volume`, plus submitted-size,
  per-aggressor matched-volume, and discarded-volume histograms (including
  zero matches/residuals). This is an overlapping subset of `F` inserts, not
  an extra operation count. Multiple matches still count as one IOC aggressor.
- `limit_lifetimes[side]`: observed LIMIT order terminations and pending
  right-censored orders by the exclusive train end. The exact-duration table
  uses a Kaplan–Meier estimate; fill and cancel are observed termination
  events, while open LIMIT residuals at `end_us` are censored. IOC residuals
  are discarded immediately and do not enter resting-order lifetimes.
- `records_in_window` and `interval_us`; prefix rows affect book state but not
  interval counts. Orders already active at `start_us` can contribute a cancel
  in the window, but their pre-window lifetime is not counted as a new
  in-window lifetime. `ignored_cancel_count` reports unclassifiable unknown-ID
  cancel rows in the interval.

The conservation rule for each side's IOC totals is
`inserted_volume == matched_volume + discarded_volume`. Inserted quantities
are requests; matched quantities come only from causal match records. They are
never conflated.

## Verification

`test_analysis.py` uses only synthetic records. It checks a multi-maker IOC,
LIMIT fills/cancels, an open right-censored order, volume conservation, and a
deterministic generated family of IOC sizes/match partitions. Hypothesis is not
installed in the prepared environment, so the bounded L1 value checks use
stdlib `unittest`; the tests do not scan data or exercise the future D02
adapter.
