# S14 preparation API

## Scope

`analysis.py` is a pure in-memory consumer of the immutable D02 train grid. It
does not open files, discover caches, fit a model, simulate orders, or calculate
trading PnL. This preparation commit uses synthetic fixtures only. No Round 1
economic rows were scanned.

The only permitted eventual input is the registered manifest
`362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`, train
`[8661, 7200000000)` us. The caller must pass only rows whose `time_us` lies in
that interval. The D02 grid is the 100 ms as-of grid, with source time and
missingness plus mid, bid/ask, top-level quantities, five levels of bid/ask
depth, cumulative event OFI, and cumulative market-market signed trade volume.
S14 reads `time_us`, `source_time_us`, `mid`, `bid`, and `ask`; extra D02 columns
pass through unchanged. Rows must remain in strictly increasing time order,
and a finite source time must be no later than its grid time. Prefix replay and
book construction remain D02 responsibilities.

## Feature definition

At grid time `t`, the rolling window is exactly `[t - 60_000_000, t)`: the
current row and all future rows are excluded. `past_mid_mean_60s` is the mean of
finite as-of mids in that window. `past_mid_std_60s` is their population standard
deviation, using the same observations; it is a past-only rolling scale, not a
fitted transform. `deviation_from_past_mean_60s = mid(t) - past_mid_mean_60s`,
`deviation_z` divides that deviation by the past scale, and
`contrarian_signal = -deviation_z`. Values are missing until the full lookback
has elapsed, there are at least two finite past mids, the current mid exists,
and the past scale is positive. `spread_ticks` is `ask - bid` when both quotes
are finite. The function accepts a shorter lookback only
for controlled synthetic checks; generated column suffixes state that duration.

## Targets and scoring

`add_forward_targets` uses the D02 grid horizons from the experiment contract:
100 ms, 1 s, and 5 s. For each horizon `h`, the target is
`mid(t + h) - mid(t)`, with `t + h` matched to an exact grid timestamp. A
missing timestamp is not filled or interpolated. A target is missing if either
mid is unavailable or if `t + h >= 7200000000` us. Target columns also retain
the requested future timestamp, future mid, and its source timestamp. The
function does not read data beyond the frame supplied by its caller.

`summarize_by_block` requires caller-supplied `block_ids`, one frozen S13/D06
block assignment per grid row, and optionally the complete `expected_blocks`
list. It reports every expected block, including empty ones, for every horizon.
It does not infer or tune block boundaries. For every block and horizon it
reports an `all` row and separate rows for every exact observed spread, plus a
`missing` spread row when quotes are unavailable. This exposes spread
dependence without selecting bins. Metrics are descriptive and risk-neutral:
counts and feature/label/joint/spread missingness, Pearson correlation between
`-deviation_z` and forward mid delta, mean signed forward move, directional hit
rate, zero-predictor RMSE, and mean forward delta. Zero-signal rows remain in
correlation/RMSE but are excluded from directional scores; zero target moves
count as half a directional hit. These are overlapping-row statistics, not
independent-trade uncertainty estimates or PnL.

Example orchestration once D02/D06 artifacts are ready (paths intentionally
omitted because this preparation does not access the dataset):

```python
features = prepare_features(d02_train_grid)
analysis = add_forward_targets(features)
metrics = summarize_by_block(
    analysis,
    frozen_s13_block_ids,
    expected_blocks=frozen_s13_block_names,
)
```

## Dependencies and outstanding interface

The expected D02 field meanings and horizon set come from
`research/round1_execution_20261107/CONTRACT.cs.md`. The immutable D02 artifact
has not arrived in this preparation phase, and the registered S13 report does
not name its block IDs. The first real analysis must verify the delivered
column names and label semantics, then pass the exact frozen S13/D06 block
labels. It must report all horizons, all blocks, counts, and missingness. No
claim about mean reversion or trading value follows from synthetic tests.
