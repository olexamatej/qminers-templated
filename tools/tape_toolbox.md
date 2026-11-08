# Tape and pattern toolbox

Use this to turn a tape into causal event features and explicit **starts when → candidate response → ends when** cases. Read the generated `AGENT_REPORT.md`, then `manifest.json`, then query a small window. Bulk CSVs belong in code, not an agent's context. Pattern responses and thresholds are illustrative hypotheses, with no demonstrated trading benefit.

The toolbox complements the [one-second quant pack](../data/README.md#quant-parser-a-prehľad-pre-agenta). That pack provides broad charts, typed arrays, OHLC, volatility and retrospective dips. This pack preserves individual callbacks, including subsecond changes and empty-book intervals. Both use the existing simulator; there is no second matching engine.

## Quick start

```bash
# After setup or simulator changes:
uv run --extra native python build_native.py
uv run python -c "from simulator.simulator import ExchangeSimulator; assert ExchangeSimulator.__module__ == 'simulator._engine_native'"

# Registered Round 3 train only; native market-only replay, no orders sent.
uv run python -m tools.tape_toolbox build \
  --input data/round3.csv.gz --out-dir data/tape_toolbox/round3-train-v1

# Apply the shipped examples, or pass a separately saved JSON rule file.
uv run python -m tools.tape_toolbox scan \
  --pack data/tape_toolbox/round3-train-v1 \
  --out-dir data/tape_toolbox/round3-patterns-v1

# Bounded output; seconds on the CLI, exact integer microseconds internally.
uv run python -m tools.tape_toolbox query \
  --pack data/tape_toolbox/round3-train-v1 \
  --start 60 --end 60.020 --limit 12
```

Output directories must be new. Failed operations publish nothing. Inputs and all outputs are hashed; consumers check artifact hashes before use. The production builder accepts only the CSV or original archive hash in the registered dataset manifest, and refuses an end beyond its train segment. `--end 60` makes a shorter prefix. There is intentionally no start option: book state and feature histories always warm from the tape origin. `--dataset` selects a different **registered** dataset manifest when a future round arrives; changing manifests is a research authorization decision. Existing tools accepting arbitrary time ranges do not grant permission to open holdouts.

No validation/test payload is replayed. Source identity hashing reads bytes of the full file; normalization reads the first boundary timestamp to stop, without interpreting its order payload. Source row order is never sorted. Equal timestamps remain separate ordered observations.

## Files and data contracts

| Pack | File | Purpose |
| --- | --- | --- |
| build | `events.csv.gz` | Normalized Insert/Cancel rows, opaque order IDs, exact time, original zero-based event index. Offline diagnostics. |
| build | `features.csv.gz` | Causal public observations at every callback; no future fields. Join to events by `event_index`. |
| build | `summary.json`, `AGENT_REPORT.md` | Counts and scope, where to look next. |
| scan | `rules.json` | Exact rule configuration; preserve every tried rule file/scan, including failures. |
| scan | `transitions.csv.gz` | Rule entry and observed exit, event identity, metric and reason. EOF closures explicitly marked censored. |
| scan | `episodes.csv.gz` | Entry values and retrospective termination/duration; never a model feature table. |
| scan | `summary.json`, `AGENT_REPORT.md` | Counts, censor reasons, durations and first three cases per pattern. Examples are chronological, not chosen by outcomes. |
| labels | `outcomes.csv.gz`, `summary.csv` | Optional future midpoint changes and descriptive grouped statistics, including unconditional controls. |
| all | `manifest.json` | Dataset/window identity, semantics, configuration, code/artifact hashes and retrospective fields. |

Reusing a pack after code changes is valid only if its recorded definitions match the intended analysis. Hashes identify captured artifacts; they do not silently regenerate stale packs. Preserve previous packs and choose a new directory for every configuration.

### Feature dictionary

Prices and price differences are ticks, quantities are lots. All `_us` fields are integer microseconds on the tape clock, with no calendar assumed. CSV preserves full Python float representations; use the existing quant NPZ for a compact typed one-second matrix.

| Fields | Definition and availability |
| --- | --- |
| `event_index`, `timestamp_us` | Original row identity; state **after this row**, including only earlier rows at the same timestamp. Both are integer identifiers. |
| `valid_book`, `segment_id`, `history_us` | Two nonempty public sides; continuity segment; time since the first valid callback in that segment. Invalid rows have no history. |
| `bid`, `ask`, `mid`, `spread` | Best prices; `(bid+ask)/2`; `ask-bid`. Mid/spread missing if either side is empty. |
| `bid_q`, `ask_q` | Aggregate lots at the best **price**, not the first individual order. |
| `bid_visible`, `ask_visible` | Total public lots within the simulator's 20-tick visibility on each side. These are not full-book depth. |
| `imbalance` | `(bid_q-ask_q)/(bid_q+ask_q)`. |
| `microprice_offset_ticks` | `(ask*bid_q + bid*ask_q)/(bid_q+ask_q) - mid`; quote-size statistic, not an established fair value. |
| `delta_mid_ticks` | Mid change from the immediately preceding valid event in the same segment; missing on reset. |
| `ofi_lots` | Event best-level OFI: `1[b>=b0]*B - 1[b<=b0]*B0 - 1[a<=a0]*A + 1[a>=a0]*A0`. Zero on segment initialization. Same convention as `dashboard/build_market.py`. |
| `trade_lots`, `signed_trade_lots` | Actual matched lots since the previous callback; buyer-initiated positive (`book_side=ask`), seller-initiated negative. Marketable LIMITs count, too. |
| `bid_age_us`, `ask_age_us` | Time since that side's best price changed, reset at continuity boundaries. Quantity-only changes do not reset ages. |
| `touch_changes_20ms` | Count of callbacks changing either best price in trailing `(t-20ms,t]`. A two-sided change counts once; initialization does not count. |
| `events_100ms`, `events_1s` | Number of valid callbacks in trailing `(t-width,t]`, including the current one. |
| `volume_*`, `signed_volume_*`, `ofi_*` | Sums in those same trailing windows. |
| `flow_ratio_*` | `signed_volume/volume`; zero with no matched volume. Use a minimum volume guard. |

Rolling windows contain only observations seen so far. Before `history_us >= width` they are partial; rules must declare their warmup. No data is extrapolated past the last event. Empty sides or a callback gap larger than `--max-gap-us` (default one second) reset histories, quote ages and continuity. Missing feature values stay missing. Query JSON renders missing numbers as `null`.

Queries print a compact feature subset plus the matching normalized source event.
Pass `--columns event_index timestamp_us bid_age_us ofi_1s` to inspect other fields.
The returned/matched/omitted counts make truncation explicit. Gzip queries scan
from the origin and verify hashes, so they bound context size rather than promise
interactive access latency. Feature extraction streams; scans retain lifecycle
records, and labels load only the five columns needed for target lookup.

Raw order payload, cancellations, IOC flags and order IDs are **offline diagnostics**, absent from the live public callback. A disappearing visible order does not prove cancellation; it may have filled or left the visible range. Order IDs do not identify participants. A submitted strategy also sees its own resting orders; reproduce features from market orders only when making an online comparison.

## Pattern lifecycle and candidate responses

[The shipped rules](tape_patterns.json) cover wide spread, buy pressure, sell pressure and repricing bursts. They are independent: several modes can be active simultaneously. They detect observable conditions, not latent trader intent, and are not an arbitrator for conflicting trading actions.

Every rule has one `feature`, a direction (`above`/`below`), an inclusive `enter` threshold and an inclusive `exit` threshold with strict hysteresis. For `above`, enter must exceed exit; for `below`, enter must be lower than exit. Optional `guard_feature`/`guard_min` are **entry-only** minimums. `min_history_us` prevents partial-window entry. Defaults are zero warmup, one-second maximum duration, zero cooldown. Unknown fields and features are rejected; there is no expression evaluation or automatic threshold fitting.

An inactive rule enters at the first eligible callback satisfying entry and guard. Between thresholds, an active rule stays active. While active, deterministic exit priority is: invalid book → callback gap/segment discontinuity → missing metric → timeout → recovered threshold. It cannot exit and re-enter on the same callback. The next eligible callback may enter after `cooldown_us`.

`deadline_us` is scheduled at entry. A timeout's `end_us` is when the **next callback observes** that the deadline passed; a silent interval does not create a timer callback. A normal recovery or observed timeout is a completed detector episode. Invalid-book, gap, missing-feature and end-of-observation closures are censored. A gap closure's duration includes the unobserved interval: do not interpret it as known continuous exposure. EOF termination is a retrospective bookkeeping row, never a live recovery. `left_censored` flags an active condition on the very first observed row. No exact economic onset is inferred.

The rule's `action_hypothesis` describes a response to test, rather than a recommendation backed by results. Repricing clusters, for example, were observed in [historical R2 research](../archive/round2/research/ifj_niche_wave_20261107/RESULTS.cs.md), but the tested opening-quote pause reduced PnL. The toolbox preserves that distinction. Absorption/reload, side-leading and insert-price hypotheses need their own additional state/features and controls; they are not inferred from generic imbalance.

For each new pattern, record this card **before reading its future outcomes** in a registered experiment report:

```text
Question / precise measured parent:
Observable entry (feature, threshold, minimum evidence and history):
Candidate response (quote side/price/size, IOC cost gate, inventory constraint):
Recovery condition, timeout, cooldown and gap handling:
Feature information interval; label horizon and information interval:
Alternative explanation and negative/control detector:
Fixed screening budget, success criterion and stop rule:
Training/fitting recipe; identical baseline and expanding fold plan:
Member / exact AI model ID / reasoning effort:
Observed results and limitations (fill in after measurement):
```

## Optional retrospective outcomes

This command is for registered train-only analysis. It never changes the feature or pattern pack:

```bash
uv run python -m tools.tape_toolbox labels \
  --pack data/tape_toolbox/round3-train-v1 \
  --patterns data/tape_toolbox/round3-patterns-v1 \
  --horizons-us 5000 100000 1000000 \
  --out-dir data/tape_toolbox/round3-outcomes-v1
```

A label is `mid_asof(entry_time+horizon) - mid_at_entry`. Target state is the last event **at or before** the target time, including all rows tied at the target; entry state is the exact entry event. Target event identity and age are retained. Labels are censored after observed EOF, across invalid-book/continuity segments, and when the last target observation is older than `--max-age-us` (default 100 ms, additionally bounded by the pack's gap threshold). No forward fill crosses a continuity break. Midpoint changes do not model executable prices, spread cost, queue position, impact, inventory penalties or 5 ms acceptance.

Controls are the first valid callback in each nonempty integer second, selected without outcomes. They are unconditional descriptive base rates; they are not matched on spread, activity, time or exposure, so a difference is not an effect estimate. `summary.csv` reports size, noncensored count, mean, median, minimum and maximum per pattern/horizon, with no significance claim. Overlapping episodes/horizons and repeated threshold trials are not independent samples.

The toolbox does not fit a model or choose a trading policy. Use the repository's [market-experiment workflow](../skills/market-experiment/SKILL.md) for empirical claims: register the hypothesis and fixed budget, choose five expanding folds with initial train fraction 0.375, remeasure the exact baseline on the same plan, fit thresholds/transforms on past fit data only, and exclude labels whose target information crosses fit/evaluation boundaries. Keep fit state and account resets explicit. A whole-train descriptive label table is not OOS evidence and does not authorize opening validation/test. Future marks may only be joined for evaluation, never fed into live features or entry rules.

For numerical work, load selected columns rather than dumping a whole tape:

```python
import pandas as pd
f = pd.read_csv('data/tape_toolbox/round3-train-v1/features.csv.gz',
                usecols=['event_index', 'timestamp_us', 'spread', 'imbalance', 'flow_ratio_100ms'])
print(f[['spread', 'imbalance', 'flow_ratio_100ms']].describe(percentiles=[.05, .5, .95]))
```

## Implementation validation

`uv run python -m unittest tests.test_tape_toolbox tests.test_profile_data` checks synthetic matching/flow, rolling boundaries, equal-time ordering, gap resets, hysteresis, timeout observation, cooldown, censoring, hash/scope refusal, failed-build cleanup, bounded query, prefix invariance and native/reference parity. These checks validate tooling semantics, not the usefulness of any pattern. There is no new dependency, database, matching model, strategy integration or automatic parameter search.

Local validation on 2026-11-08: all 17 targeted tests passed with native replay.
The 12 toolbox tests also passed in a separate `QMINERS_PYTHON=1` process, with
the native-only parity test skipped there. A full Round 3 train build produced
1,439,836 rows and 32 columns (61,236,724 bytes compressed); the four example
rules produced 19,801 lifecycle episodes. Outputs are under
`data/tape_toolbox/round3-train-v1` and `data/tape_toolbox/round3-patterns-v1`.
Real-data future labels and strategy performance were not measured.


## Worked strategy test

The [registered pressure-lifecycle test](../experiments/r3-20261108-003623z-pressure-lifecycle/README.md)
uses the shipped buy/sell rules unchanged and evaluates five policies on the same
Round 3 train expanding folds. Pressure had +0.161 ticks of directional drift
after latency, while the one-lot 100ms crossing proxy was −1.156 ticks. Capping
new opening quotes gained 1,345 PnL (+0.812%) in five of five folds; instantaneous
and reversed-direction controls gained 1,044 and lost 1,711 respectively. The
lifecycle failed its predeclared 2% screen and was archived without tuning or
promotion. This is a worked test of information, action and termination, with
limited positive development evidence; it does not establish an optimal policy.


## Feature-by-feature sensitivity

The [92-case follow-up](../experiments/r3-20261108-005942z-feature-sensitivity/README.md)
tests nine signals separately, changing one of window, entry, recovery or response
strength at a time. It retains [all 90 settings](../experiments/r3-20261108-005942z-feature-sensitivity/sensitivity.json)
and two parity controls across 460 train folds. Each feature has a separate
hypothesis/report; no feature stacking or joint parameter search was performed.

The measured shapes matter more than the largest development score: longer flow
and touch windows helped, loose touch/microprice entries hurt, queue-preserving caps beat pure-opening pulls for flow, touch, microprice and OFI, OFI reversal outperformed the assumed direction,
and forcing inside-price improvement on wide spreads lost heavily. Momentum’s
best raw gain came with extra penalty; some of its thresholds were behaviorally
identical because midpoint moves are half-tick quantized. The full gain/risk/control
screen passed zero candidates. Read the per-feature cards before reusing a response.
The shared `feature_state.py` is a bounded standard-library recorder, embedded
in each frozen candidate’s standalone source; its default flow states match the
original event pack and its policy matches the earlier pressure run exactly.
