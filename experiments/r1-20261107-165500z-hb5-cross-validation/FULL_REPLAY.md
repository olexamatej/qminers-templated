# Continuous HB5 full-dataset replay

User-requested follow-up: one continuous native replay of **all 4,411,336 events** in [0,12000), with no resets at 3600, 7200 or 9600 seconds. Last market event: 11999999025 µs. Native replay completed successfully in 122.18 seconds.

The already selected expanding-CV configuration was used unchanged: original HB5 policy SHA-256 `f2747b98c75305e9d73efcecb9fdb62bce862259ee73be3e5bfa43cc7609bd58`, with the frozen forecast coefficients from `selected_configuration.json`. No new fitting, tuning, synthetic data or strategy/engine edits. Online calibration retained its normal causal behavior for the full continuous run. Attribution: olexamatej / gpt-6.1-sol / medium.

| Metric | Value |
| --- | ---: |
| PnL after inventory penalty | 694498.73 |
| PnL per nominal second | 57.874894 |
| Maximum drawdown (1-second samples) | 638.00 |
| Inventory penalty (already deducted) | 1019.27 |
| Distinct filled user orders | 22303 |
| Traded volume | 2291186 |
| Mean absolute inventory (time weighted) | 76.2679 |
| Maximum absolute inventory (all private updates) | 179 |
| Final inventory | 100 |

This is a continuous full-tape replay including the forecast fit interval [0,9600), with known prior exposure. It is **not an OOS score**, and must not be substituted for or summed with the independent reset-fold results. Official private competition score remains unavailable. Terminal inventory uses the existing market-liquidity sweep valuation, with normal EOF pending-order drain.

[Result](runs/full-20261107T180044622967Z/result.json), [metrics/outcome](runs/full-20261107T180044622967Z/outcome.json), [request/provenance](runs/full-20261107T180044622967Z/request.json), [frozen configuration](runs/full-20261107T180044622967Z/selected_configuration.json), [PnL and inventory plots](runs/full-20261107T180044622967Z/curves.html), [PnL CSV](runs/full-20261107T180044622967Z/pnl.csv), [inventory CSV](runs/full-20261107T180044622967Z/inventory.csv).

Reproduce from repo root (new append-only run ID each time):

```bash
OPENBLAS_NUM_THREADS=1 .venv/bin/python experiments/r1-20261107-165500z-hb5-cross-validation/full_replay.py --data data/snapshots/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.csv
```

The run asserts the original data and policy hashes, native backend, the full event count, exact final market timestamp and agreement between strategy and simulator terminal inventory. Existing cross-validation and final-replay evidence remains unchanged. No promotion or competition submission.
