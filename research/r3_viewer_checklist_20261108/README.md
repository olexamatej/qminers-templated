# R3 incumbent: backtest viewer checklist

## Diagnostic plan, recorded before the observer replays

2026-11-08. LufyCZ / gpt-6.1-sol / high (detected by the repository attribution helper).
This applies the [checklist](../../experiments/FUTURE_STRATEGIES.md#backtest-viewer-checklist--questions-before-trusting-a-better-score)
to existing frozen strategies; it changes no trading policy and makes no promotion claim.

Target: active `r3-regime-fv`, C003, strategy SHA-256
`2fe9d821f94c0dbb29c629e8aeb227641a8e3e56a0d647f1578e5b4dbbdfc9ec`.
`experiment.py focus` identifies it as the top development score in its compatible
R3 fixed-fit cohort. Parent: C001 r2-regime. Original runs:
[C003](../../experiments/runs/20261108T010012657393Z-b7a8413552ad/outcome.json),
[C001](../../experiments/runs/20261108T005753577807Z-54b02ed91e21/outcome.json).
The original pair passes `experiment.py compare`: 217012 versus 206293, +10719,
winning 4/5 folds. These scores are reset-account fold sums, not a continuous replay.

Budget: exactly two native expanding walk-forward evaluations, one per frozen source,
with the existing `--observe-execution` observer. Five folds, initial train fraction
0.375, fixed coefficients; C003 model available at 1350000000 us, C001 at 0.
Both use the same locked R3 train schedule, 5 ms latency and competition risk settings.
No strategy edits, parameter search, new fitting, validation/test access or submission.
The current runner differs from the original in three captured files, so recapture both
candidates under the existing registered hypothesis and compare this new pair. Verify
source hashes and PnL/curve parity with the originals before carrying conclusions over.

Questions: aggregate maker/taker one-second fill markouts, time near the inventory band,
penalty-implied breach duration, block concentration, directional exposure, aligned
parent losses and terminal valuation. Use 60-second tape-aligned blocks split at fold
boundaries, with 300/900-second sensitivity checks. Reuse `dashboard.analysis` and the
train-only quant grid after reading its manifest. Preserve partial-block durations.
Do not infer cancellation-race causality from aggregate observer counters. Full event
traces, exact FIFO rank and per-fill regime attribution remain unknown if not recorded.

## Results

Pending the two diagnostic replays and saved-curve analysis.
