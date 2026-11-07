# S11.adapter — D02 correspondence before measurement

This checkpoint uses synthetic fixtures only. No original Round 1 tape, real
TRAIN grid or event payload was opened. `handoff.json`, `verification.json` and
`ARTIFACT_CONTRACT.md` remain historical prepare evidence. This document records
the explicit adapter policy chosen before any S11 economic measurement.

## Two definitions, preserved explicitly

`ofi.event_ofi`, `ofi.causal_grid`, and `consumer.evaluate`'s default
`ofi_policy="empty_sentinel"` retain the prepare definition: initialize from an
empty book and include empty-side arrival/removal contributions. They return the
existing `s11-analysis-v1` schema (now also naming `ofi_policy`).

D02 source `research/round1_execution_20261107/causal.py` at
`947f1faf80447fb8216b8e6a9e08a472251845bd`, SHA256
`16aec388108ecf02c698816a180b19a3523c959fbd784967bbaefff82df5404b`, instead
initializes with `previous=None`. Its `ofi(previous,current)` returns `(0,0)`
for initialization or whenever either consecutive state lacks either side.
Otherwise it returns `(Cont event OFI,1)`. Its published cumulative sum never
resets, and `ofi_valid_transitions` is a **cumulative** count, not a per-window
flag. The original captured artifacts and evidence are unchanged.

The adapter requires `ofi_policy="d02_consecutive_two_sided"`. It passes D02
`ofi_cumulative` through unchanged and returns `s11-analysis-v2`. For a window
`(t-100ms,t]`, let `N` be cumulative event sequence and `V` be cumulative valid
transitions. The flow `C(t)-C(t-100ms)` is available **only if**
`N(t)-N(t-100ms) == V(t)-V(t-100ms)`. An omitted invalid transition makes that
window unavailable, even if both sampled endpoints are two-sided. Cumulative
offsets caused by old omissions cancel on later fully valid windows. There is
no reset or future backfill. A genuinely quiet window has both differences zero
and remains an observed zero. The first grid and any window extending before
its descriptive block are unavailable.

This requires supplemental `events.csv.gz` **position fields only**: `sequence`
and `timestamp_us`. Grid `ofi_valid_transitions` alone cannot distinguish quiet
windows from omitted transitions; source time alone cannot count tied rows.
The adapter joins by source order and time `<=t`, including all ties, and checks
that each grid source equals the last such event. No supplemental event economic
field contributes to the feature. CSV decompression/parsing necessarily processes
TRAIN artifact bytes; this is deferred to the coordinator-authorized measure run.
This reader is specific to the supplied dataset with `prefix_rows=0`, sequences
starting at 1, and 2,646,627 TRAIN events; it rejects a different prefix convention.

## Artifact boundary

`d02_adapter.read_grid(grid, events)` verifies both file hashes before parsing.
Defaults are the coordinator-provided immutable hashes:

- `grid_100ms.csv`: `6dfc53fa56157fb018ef159d8d834c8d484f4e356e90543e4d7668919b0df81b`
- `events.csv.gz`: `993464fa3d582e974cd194db91840723c2b724a67a3d05f2abac6ef0000416ec`

Default complete mode requires exactly 71,999 grid rows,
`100000,200000,...,7199900000`, and 2,646,627 consecutive TRAIN event positions.
The output is `list[ofi.GridPoint]`. Mapping:

| D02 | GridPoint |
| --- | --- |
| timestamp_us | grid_us |
| source_timestamp_us | source_us (`-1` or empty -> None) |
| bid, ask | bid, ask (empty -> None) |
| bid_qty, ask_qty | bid_qty, ask_qty (empty -> 0; consistent side flags required) |
| ofi_cumulative | event_ofi_cumulative (signed integer, unchanged) |
| ofi_valid_transitions | ofi_valid_transitions (cumulative) |
| supplemental sequence as of t | event_count (cumulative) |

The boundary rejects non-TRAIN times, gaps, reorderings, bad source times,
inconsistent side missingness and invalid counters. `evaluate` also checks
counter differences and requires explicit D02 policy for points carrying D02
counters. Fixtures supply their own hashes and `complete=False`; the CLI exposes
neither override. The CLI never accepts the original tape and writes exclusively
to a new output file. Hash verification is not a new proof of D02 reconstruction;
upstream summary/coordinator-verification remain the source for that claim.

## Paired S09 comparison and purge

Both S11 flow and S09 touch imbalance are recomputed through the same
`consumer.evaluate` call on exactly the same rows. Current/label BBO must be
valid, the feature window available under the chosen policy, the exact grid
endpoint must exist, and **t+h < block_end**. A label exactly at block end is
purged. Every source is `<=` its grid time. Horizons, three 40min blocks,
60s paired cluster bootstrap, seed and 2,000 resamples are unchanged.

S09's standalone summaries use a broader mask (no OFI window availability
requirement). They cannot be subtracted from S11 as paired results. The S09
baseline reported by this consumer is explicitly restricted to S11's common
mask. Synthetic checks call S09's actual `touch_imbalance` and `asof_targets`
functions to check feature/target correspondence, including exact block-end
purge. No S09 implementation or captured evidence is edited.

## Controlled correspondence and next dispatch

The actual D02 extractor processes a generated tiny CSV through its engine and
FIFO reference, then the new reader consumes those generated artifacts. A bid
`100@10 -> 101@7 -> 100@20` is constructed by adding the deeper 10 lots while
101 is best, then removing 101 at the grid timestamp. Event flow is `+7+0-7=0`;
sampled endpoint OFI is `+10`. Initialization differs by a cumulative constant
(`-2` for the empty-sentinel reference vs `0` for D02 in this fixture), while the
complete valid-window difference matches. An ask removal and replacement inside
one window invalidates that window despite valid sampled endpoints; later quiet
windows recover without imputation. Other checks cover initial missing cells,
equal-time order, integrity rejection, and 1,000 seeded generated transitions.

**Not executed here.** After the coordinator reserves an analysis slot and
explicitly dispatches S11.measure, run from the integrated checkout containing
this adapter (choose a new output path if this one ever exists):

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
/home/dev/projects/personal/qminers-templated/.venv/bin/python \
experiments/r1-20261107-121500z-s11/d02_adapter.py \
  --grid /home/dev/.t3/worktrees/qminers-templated/t3-b9b03309/logs/campaign/d02/train-v1/grid_100ms.csv \
  --events /home/dev/.t3/worktrees/qminers-templated/t3-b9b03309/logs/campaign/d02/train-v1/events.csv.gz \
  --output experiments/r1-20261107-121500z-s11/analysis-d02-train-v1.json
```

This is an analytical result, with nine block/horizon cells, policy/missingness,
paired metrics/intervals and input provenance; it contains no PnL or tracker run.
D04/D05/D06 evidence acceptance and economic interpretation belong to the
coordinator. This adapter checkpoint establishes correspondence on bounded
synthetic inputs, not real-artifact efficacy, runtime or an economic contribution.
