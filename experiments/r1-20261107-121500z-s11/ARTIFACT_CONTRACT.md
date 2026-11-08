# S11.prepare: expected D02 artifact and S09 pairing

This is a proposed consumer contract, not a claim that D02 already emits these
column names. Coordinator must check and map the verified D02 schema before
S11.measure. No real dataset or economic suffix was opened for this preparation.

## Event definition

For each original market CSV row, compare the post-row BBO with the post-row BBO
of the immediately preceding row. Begin reconstruction at the market prefix with
an empty book. Preserve equal-time row order. A market row that matches several
orders contributes one transition after processing the complete row, rather than
one transition per internal match. Ignore no BBO transition during aggregation;
an unchanged BBO contributes zero. BBO quantities aggregate **all individual
market orders at that best price**, rather than selecting the first order.

With old/new bid prices `b0,b1`, ask prices `a0,a1`, and corresponding aggregated
quantities `B0,B1,A0,A1`, the contribution in lots is:

```text
e = 1[b1 >= b0] B1 - 1[b1 <= b0] B0
  - 1[a1 <= a0] A1 + 1[a1 >= a0] A0
```

The comparisons are inclusive: unchanged bid price contributes `B1-B0` and
unchanged ask price contributes `A0-A1`. An absent bid has price negative infinity
and quantity zero; an absent ask has price positive infinity and quantity zero.
The implementation branches on absence without storing infinite prices. Removal
of a bid contributes `-B0`, arrival `+B1`; removal of an ask contributes `+A0`,
arrival `-A1`. Both absent contributes zero. The first row is a transition from
empty, not an arbitrary reset to zero at the first valid two-sided book.

`C(t) = sum(e_i for original rows with time_i <= t)`. All rows at a grid time are
included in their original order, using the last row as the BBO source. Never
reset C at a 40-minute block. Empty sides do not invalidate or reset C.

The feature is `X(t) = C(t)-C(t-100000)` for the causal window `(t-100ms,t]`.
It is **not** `event_ofi(BBO(t-100ms),BBO(t))`. A bid `100@10 -> 101@7 -> 100@20`
contributes `+7-7=0`; the sampled-endpoint formula gives `+10`.

## Input schema and API

Dataset canonical CSV hash:
`362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`.
Only TRAIN `[8661,7200000000)` us is allowed. The expected complete grid is
`100000,200000,...,7199900000`: 71,999 rows at 100ms, aligned to the time origin.
The consumer also accepts a contiguous subset for synthetic checks; the caller
must require full coverage before describing a real result as the complete train.

| Column / GridPoint attribute | Type | Meaning |
| --- | --- | --- |
| `grid_us` | int | Decision time, strictly increasing in 100,000 us steps |
| `source_us` | int or null | Last original market row time <= grid time; null before any row |
| `bid`, `ask` | int or null | Best prices after that row; null for an empty side |
| `bid_qty`, `ask_qty` | nonnegative int | Aggregated touch lots; exactly zero iff that side is absent |
| `event_ofi_cumulative` | signed int | C(grid_us), including all prefix transitions |

Do not fill missing prices from the future. Source age can be nonzero; repeated
source timestamps and unchanged stale books are legitimate. A valid two-sided
example requires non-null source, both sides present and bid < ask. A missing or
crossed BBO is excluded as current/label state. C remains usable through missing
one-sided states. D02 must also provide artifact path/hash, source commit, dataset
hash, extraction bounds, grid definition and prefix/causality verification.

`consumer.evaluate(sequence_of_GridPoint, replicates=2000)` returns a JSON-safe
`s11-analysis-v1` dictionary. Import from this directory (or add its absolute path
to Python's module search path). No tape reading, fitting, runner registration,
simulator execution or file output occurs. `ofi.causal_grid` is a synthetic
reference adapter with one pending lookahead item, **not** a safe raw-tape reader;
D02 owns the guarded train extractor.

## Identical examples for S09 and S11

Use this exact common mask for both features. The first row is excluded because
the preceding grid C is unavailable. Within each block, require the full backward
100ms feature window to fit inside the block; thus its first grid time can also
be excluded. Current and future BBOs must both be valid, and the previous grid
must have a source for cumulative differencing. Imbalance is
`(bid_qty-ask_qty)/(bid_qty+ask_qty)` at t. S11 has no fitted transform or threshold.

For each horizon h in `{100000,1000000,5000000}` us, the target in ticks is
`mid(t+h)-mid(t)`, where mid is `(bid+ask)/2` using the corresponding causal grid
row at t+h. Require `t+h < block_end` (strict); label source is consequently also
strictly below the boundary. The three fixed blocks are
`[8661,2400000000)`, `[2400000000,4800000000)`,
`[4800000000,7200000000)`. This purges labels at **each** block boundary.

Counts, positive/negative/zero feature counts, `mean(sign(X)*target)` (zero signs
contribute zero and remain in the denominator), and Pearson correlation are
reported separately for both features on the same rows. A zero predictor has
signed-target mean zero and undefined correlation. Empty sets have null means;
constant features or targets have null correlations. Missingness counters overlap
and must not be summed as mutually exclusive exclusions.

Bootstrap: forty nonoverlapping 60s clusters anchored at each block start, including
empty clusters. Resample 40 clusters with replacement 2,000 times with NumPy
`default_rng(20261107)`. Reinitialize at each block/horizon so paired feature and
difference calculations use identical draws. Preserve every example in each drawn
cluster, then recalculate pooled metrics (sample counts may vary). Use 2.5/97.5
percentiles of defined replicates; disclose the valid replicate count. Also report
paired differences S11 minus S09. Overlapping horizon labels mean these are block
bootstrap uncertainty estimates, not independent-event confidence claims.

Coordinator must confirm S09 adopts this same mask/target or rerun its feature
through this paired consumer; separately computed S09 aggregate summaries are
insufficient evidence of identical examples. No predictive superiority, PnL,
trading contribution or promotion is established by synthetic checks.
