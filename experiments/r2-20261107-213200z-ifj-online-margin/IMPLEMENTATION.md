# Family B — causal online IOC margin calibration

Implemented by Dominik Huml / `gpt-6-astra` / high, 2026-11-07.
Parent source: `../r2-20261107-205200z-insert-fair-jump-mm/strategy.py`,
SHA-256 `e5e5fe0247820c6b0b024f9adc86bbb18ed76bf516287ef3b1188d7001ef058b`.
The preregistration in README.md is unchanged.

## Hypothesis and exact mechanism

A bounded correction to the original IOC margin may compensate for persistent
underprediction or overprediction on strong take opportunities. This is a
hypothesis, not an observed economic improvement.

The original features, coefficients, intercept, forecast clipping, volatility
gate, passive pricing, order sizing, risk guards, unwind and sniper methods are
preserved. The added mechanism observes each valid two-sided public snapshot
after the original volatility update and before IOC decisions. It changes only
the ordinary take thresholds; private fills can consequently cause different
inventory and later passive actions through the unchanged original policy.

At most one sample is admitted per 50,000 microseconds (20 Hz total, not per
regime). A sample requires original takes enabled, spread <= TAKE_MAX_SPREAD,
opposite touch quantity >= OPPQ_LO, and `abs(pt) > spread/2 + original_margin`.
The original margin is TAKE_TH_G when gated, otherwise TAKE_TH. Sampling does
not require a fill, inventory room or expiration of the execution cooldown.
This avoids selecting labels based on the calibrated decisions or fill success.
It does not sample newly admitted weaker opportunities. It records the source
mid, signed forecast, direction, source regime and maturity time `t + 500000`.

At the first valid public callback at or after maturity, the target is the
piecewise-constant valid midpoint at `t + 0.5 seconds`, minus the source mid.
If callback time equals maturity, its current mid is used; if later, the previous
valid callback's mid is used. Every valid callback processes maturity, so that
previous mid is the as-of value, not a later post-horizon move. Invalid or
one-sided books do not supply a midpoint. At repeated equal timestamps this
uses the first observed qualifying event at maturity, without looking ahead to
later events at the same timestamp. No timer or end-of-tape future price is
invented; unresolved samples remain unconsumed.

For direction `s` and fixed take forecast `pt`, the directional edge residual is
`r = s * (mid(t+0.5s) - mid(t)) - abs(pt)` in ticks. Equivalently, both realized
and predicted touch-relative edge subtract the same source half-spread, which
cancels from this residual. This is a midpoint markout calibration, not realized
fill PnL and not a model of fill prices, 5 ms latency or liquidity impact.
Residuals are clipped to +/-6 ticks. Each matured observation updates an EWMA
initialized at zero: `e += alpha * (clip(r) - e)`, with
`alpha = 1 - exp(-0.05 / CAL_TAU_S)` at the fixed 20 Hz sample setting.
CAL_TAU_S therefore measures opportunity time: the nominal e-folding time at
20 admitted samples/sec. Sparse opportunities and separate regimes adapt more
slowly in wall-clock time; inactivity does not decay state or magnify a sample.

With CAL_SEPARATE=1, calm/gated EWMAs are independent, and each observation
updates its origin regime even if the regime changes before maturity. With 0,
all samples and decisions share bucket 0. Current-regime correction is
`c = clip(CAL_GAIN * e, +/-CAL_CLAMP)`. After original side-specific/reducing
margins are calculated, each threshold becomes
`max(half_spread, original_threshold - c)`. Positive residual lowers the margin;
negative residual raises it. Thresholds never fall below the half-spread.
The same directional-quality correction applies to both buy and sell takes.
The original execution cooldown and all sizing/lifecycle logic still apply.

State is bounded: at most 16 pending tuples, two EWMAs, two diagnostic counters,
one previous midpoint and one sample timestamp. Mature entries are removed
before new sampling. When full, the current sample is skipped rather than
replacing an older pending label. At the fixed horizon/rate there are normally
at most 10 outstanding samples. EWMA magnitudes stay <=6; applied correction
stays within CAL_CLAMP. Each strategy instance starts fresh; no offline fits,
future-fold weights or persistent calibration state are loaded.

**Source discrepancy:** the parent report describes a target from decision time
+5 ms to +H. Its actual `tools/fit.py` computes
`y = mid_at(t + H * 1e6) - mid`, using an as-of midpoint lookup. This family
follows that implemented decision-mid target at H=0.5 seconds. It does not
change the original fitted coefficients or claim a latency-offset target.

## Controls and parameter manifest

`CAL_ENABLE = 0` bypasses observation and threshold changes, including when
calibration state already exists. It restores original order behavior.
`configs.json` is a list of `{name, params}` class-constant overrides: one
`B_control_disabled` and 72 enabled variants from the full Cartesian grid:

- CAL_GAIN: 0.25, 0.5, 1.0.
- CAL_TAU_S: 2, 10, 60 opportunity seconds.
- CAL_CLAMP: 0.25, 0.5, 1.0, 2.0 ticks.
- CAL_SEPARATE: 0, 1.

Apply overrides to the class before construction, because EWMA alpha is
initialized in the constructor. Defaults are gain 0.5, tau 10, clamp 0.5,
separate regimes enabled. All variants retain a fixed 0.5-second label,
50 ms minimum sampling gap and the exact original model/risk settings.

## Verification and actual results

L0 synthetic examples and action-level differential checks were selected for
causal maturity, bounded resources, regime routing and disabled equivalence.
No retained external model or economic replay was created.

Command (repository root):

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. /home/dev/projects/personal/qminers-templated/.venv/bin/python -m unittest discover -s experiments/r2-20261107-213200z-ifj-online-margin -p test_family.py -v
```

Actual result: **7 tests passed**. Tests verify the exact parent SHA; 72 distinct
enabled configurations plus one disabled control; identical ASTs for every
existing method except initialization and the public callback; fixed coefficient
identity; no update at 499999 us and update at 500000 us; mirrored directional
labels; as-of pricing across a callback gap; origin-regime routing and pooling;
20 Hz sampling and queue/EWMA/correction bounds; weak-opportunity exclusion;
buy/sell IOC threshold changes and unchanged 50 ms execution cooldown; unchanged
passive actions with IOC disabled; and original-versus-disabled action, order,
inventory and forecast parity through 600 synthetic callbacks including fills
and cancel acknowledgements. These use the actual public model/context types,
but do not run the simulator or calculate economics.

Workspace preflight: expected root matched, branch
`experiments/r2-ifj-astra-20261107`, HEAD
`3d9571e85321382d0a409a6c682c45d5eaccd7e1`, initially clean. Remote freshness
and runtime readiness were not checked. A cached default-checkout remote-lag
warning was observational; no fetch, switch, stash or service start occurred.
Only this owned directory was written; no commit, index, catalog, campaign-state
edit, upload or child agent was used.

**Economic results: not run.** Coordinator owns the sole Lufy uploader. Remote
five-fold WF comparison, disabled-control fold parity, performance/resource
measurement and sandbox upload acceptance remain unverified. The remote API
currently exposes WF only; the user-authorized continuous full-tape result is
unavailable, and a sum of fold PnLs must not be reported as full-tape PnL.
The original fixed-fit provenance and exposed-data limitations remain those of
the preregistration. No promotion claim is made.
