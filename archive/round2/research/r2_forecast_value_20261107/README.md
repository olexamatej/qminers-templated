# R2 forecast value: preregistration

Member: Dominik Huml; model gpt-6.1-sol; effort low.
Hypothesis: original HB5 forecast-dependent behavior adds economic value versus zero forecast.
Baseline: fixed HB5, R2 train [67,3600000000) us, five expanding folds, init .375, model available 67 us. No fit.
Variants: zero returns (0, qi) from _features and zeroes pred2; fair-only zero sets FAIR_K=FAIR_K_S2=0 with original pred/takes. All other baseline/risk unchanged.
Criterion: positive paired total delta, >=3/5 wins, no worse worst fold and no greater penalty. Otherwise no demonstrated benefit.
Interpretation: zero includes disabling signal-dependent takes/ENTRY; tests total forecast-dependent behavior, not isolated predictor accuracy.
Verification: L0 feature-output probe over nonzero/zero feature cases; exact source diff; runner receipts, backend assertion and matched five-fold table.
Status: preregistered locally, awaiting lead central integration before measurement.

## Actual results and independent verification

Economic replays were run by lead Dominik Huml / claude-opus-5-5 / high, registered before measurement in `a780543`. This worker (Dominik Huml / gpt-6.1-sol / low) independently checked frozen receipts and ran probes; no duplicate replay was started. Central campaign registration/catalog remains lead-owned.

| Fold | HB5 fixed | Zero forecast | No passive skew |
| --- | ---: | ---: | ---: |
| 1 | 16207.00 | -1161.51 | -1430.44 |
| 2 | -27092.00 | -39580.00 | -34674.00 |
| 3 | -10118.13 | -13635.59 | -12253.72 |
| 4 | 13082.00 | 9655.00 | 9940.00 |
| 5 | 22420.00 | 16880.00 | 17176.00 |
| Total | 14498.87 | -27842.10 | -21242.16 |

HB5 beats both variants in 5/5 folds. HB5 minus zero = **42340.97**; HB5 minus no-skew = **35741.03**. Penalties: 545.13 / 840.10 / 2068.16. Filled order IDs: 4654 / 6448 / 6360; traded lots: 464402 / 544434 / 561213. Worst folds: -27092 / -39580 / -34674. More fills did not improve economic value.

Continue: retain original forecast-dependent behavior and passive skew on this evidence. Defer: zero/no-skew deployment. Uncertain: standalone predictor accuracy, mechanism interaction and generalization outside these development folds. No validation/test data or submission used.

This is total forecast-dependent behavior versus zero, including signal takes and ENTRY becoming inactive. No-skew retains predictions, takes and ENTRY; its delta is the conditional marginal value of passive skew under this policy. The two deltas must not be treated as additive attribution or universal predictor quality.

Verification: `collect.py` passed equality checks for full evaluation plan (fixed, five expanding folds, initial .375, availability 67 us), dataset, environment, expected and actual native backend, execution settings, params and every non-strategy captured source hash. Independent native build succeeded; frozen-source `probe.py` passed 10 zero outputs, 10 identical HB5/no-skew predictions and unchanged TAKE_TH=.85 / ENTRY_U=-.2. Direct SHA-256 of shared cached CSV matched 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4. Hashing verified identity without analysis of locked suffix.

Evidence: [receipt metrics and paths](receipts.json), [frozen probe](frozen_probe.json), [collector](collect.py), [probe](probe.py). Runtime/library copies and local native artifacts are ignored under `runtime/`; canonical frozen source is retained in the linked central runner records. UV install DNS failed; independent build used the lead Python interpreter read-only via `uv run --active --no-sync --extra native python build_native.py`, without copying its venv or compiled engine.
