# Family C implementation

Dominik Huml / `gpt-6-astra` / high. Implemented 2026-11-07. Economic results: **not run**. Coordinator alone owns remote uploads and campaign state. Preregistered README is unchanged.

Parent: `experiments/r2-20261107-205200z-insert-fair-jump-mm/strategy.py`, SHA-256 `e5e5fe0247820c6b0b024f9adc86bbb18ed76bf516287ef3b1188d7001ef058b` (verified before copying and in tests). The candidate is standalone, with the original `InsertFairMM` class. Original constants, feature calculations, fixed OLS coefficients, volatility calculation, passive quote calculation, sizing, fills, unwinds and same-side pending take/sniper guard are retained. No fitting or new forecast input.

## Exact timing behavior

`C_ENABLED=0` disables every new decision and state update relevant to trading and restores the original 50,000-us take cooldown. Extra initialized fields are inert. With additions enabled, callbacks at or after that original cooldown retain the original eligibility; the addition only opens earlier opportunities.

Before 50 ms, a take needs all original eligibility/size checks, at least `C_FAST_US` since the last **sent** take, and a strong current forecast in the permitted regime. Strong means signed forecast minus the original half-spread-plus-take-margin threshold is at least `C_REINFORCE` ticks. The original gated/reducing take-margin selection is respected. It then needs one of:

- Reinforcement: same direction as the last sent take, with forecast magnitude increased by at least `C_REINFORCE` ticks since that take.
- Reversal: current strong forecast opposite to the forecast at the last sent take.
- Confirmation: strong same-direction forecasts observed over at least `C_PERSIST_US`; zero disables this route. This is elapsed public-event time, not a count of callbacks and not a future label.

The confirmation streak starts on the first strong applicable observation. Weak/zero/opposite signals, a disallowed regime, an invalid book, an over-limit spread, or an active unwind break it. Every successfully sent take resets it. Insufficient size or a pending same-side take/sniper does not advance the last-take time or forecast anchor. Confirmation tracks observed forecasts; quiet gaps contain no observations and do not independently reset it. All decisions use the current valid snapshot and prior state only, with constant added memory and work per callback. Order submission retains the engine's 5-ms latency.

Passive decisions may naturally differ after an added take consumes room or cancels a quote, but their calculation and execution rules are unchanged. Faster opposite-side takes remain subject to the parent's guards; no new risk policy is introduced.

## Manifest

`configs.json` is a list of `{name, params}` class-constant overrides. It contains `C_disabled` plus 72 enabled candidates, all names starting with C:

| Constant | Grid |
| --- | --- |
| `C_REINFORCE` | 0.25, 0.5, 1.0 ticks |
| `C_FAST_US` | 5,000, 15,000 us |
| `C_PERSIST_US` | 0 (impulse only), 5,000, 15,000, 30,000 us |
| `C_REGIME` | 0 both, 1 calm only, 2 gated only |

Cartesian product: 3 × 2 × 4 × 3 = 72. Defaults enable threshold 0.5, minimum interval 5 ms, persistence 15 ms, both regimes. The normal 50-ms cooldown is never lengthened.

## Verification

Feature-verification selection: bounded synthetic examples and callback/private-event traces; observable rules are disabled parity, causal confirmation, exact minimum interval, and preserved pending/risk guards. No retained formal model or local economic replay.

Run from repository root:

```bash
PYTHONPATH="$PWD" /home/dev/projects/personal/qminers-templated/.venv/bin/python -B experiments/r2-20261107-213200z-ifj-signal-timing/test_family.py
```

Result: **11 tests passed**. Checks cover all 72 enabled parameter sets, disabled exact 50-ms boundary, buy/sell symmetry, strengthening/reversal, weak-signal rejection, confirmation maturity and resets, calm/gated applicability, pending take/sniper states including cancel-sent, capacity/unwind guards, source hash, unchanged original constants and untouched method ASTs. A 600-callback deterministic synthetic trace with private fills/cancels/rejections matches original sends/cancels, order state, inventory and statistics at each step and produces over 100 order actions. Initial noisy fixtures generated too few actions; the final fixture uses mostly stable books with occasional changes so the parity assertion is meaningfully exercised. Tests exercise strategy callbacks using the public strategy context; they do not run the exchange matching engine or establish profitability.

Preflight: assigned Git root confirmed; branch `experiments/r2-ifj-astra-20261107`, HEAD `48976da9f0fd5da97ac58675c5cd5ab5571ffe05`. Existing unrelated dirty files were preserved. Remote freshness was not checked; preflight warned about cached main divergence. Only the four requested files in this directory were created; no commit, index, catalog, campaign-state write or upload.

Economic confirmation remains for the coordinator: remeasure disabled control against exact parent through Lufy's remote runner on identical five-fold expanding WF. Unit parity is not fold-metric evidence. Full continuous tape is user-authorized but currently unavailable through the WF-only API; no full-tape PnL is reported or inferred by summing folds. Native backend readiness must be established on the remote execution host; this implementation task did not launch or validate a local simulator.
