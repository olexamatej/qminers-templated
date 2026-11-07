# D1 toxicity v2 implementation evidence

Implemented by Dominik Huml / gpt-6.1-sol / low on 2026-11-07.
Worktree: `/home/dev/.t3/worktrees/qminers-templated/t3-0e097303`.
Branch: `t3/toxicity-model-v2` (initially observed as `t3/0e097303`), base `d54cacaa7d2bb728ee7b603835001f756a56c710`.

Hypothesis and mechanism come from the existing campaign D1 specification and
its requested v2 extension: append touch imbalance, count/quantity disagreement,
jump age, depth and queue change to v1. This implementation does not test a
trading-performance hypothesis. All reported fits are in-sample diagnostics.

`build_v2` retains the v1 feature prefix, labels, weights and eligible events.
`fit_v2` uses the same weighted standardization, alpha=1 ridge and weighted
activation quantile, and adds `version: 2` to `tox_fit.json`.
The combined recipe calls the unchanged HB25 fitter and then `fit_v2`.
The standalone TOX-B strategy stores callback queues over one second and mid/path
history over ten seconds. Jump state is a single timestamp. Its HB25 feature
method and toxicity edge policy are AST-identical to v1.
The existing `tox.py` source is an unchanged byte prefix of the extended file;
all three v1 strategy files remain untouched.

Interpretations and boundaries:

- `ljmp` uses consecutive valid market callbacks, including a move exactly five
  ticks. It is `log1p(60)` before any observed jump and after a jump ages 60 s.
  Online history starts when the strategy starts. A native test resets the online
  strategy at a later callback and compares against offline prefix history after
  60 s of that fresh history.
- `dlq` uses the last callback at or before exactly `t-1 s`, including unchanged
  midpoints and changed touch prices. It is zero when that row does not exist.
  The queue deque retains the boundary anchor and more recent callbacks.
- Second-level depth means the existing market.npy columns 5/6, which represent
  prices exactly one tick behind the touch, matching HB25 extraction.
- Spearman is unweighted, as in v1. R², standardization and the activation share
  are volume-weighted. Constant feature columns use sd=1.
- The expanding plan is five folds, initial train fraction 0.375. Extraction stops
  at the final fit cutoff, 3150000008 us. No validation/test data was replayed.

Verification used native callbacks, seeded synthetic feature parity, independent
hand-calculated feature values, mutation of post-cutoff rows, an exact v1 feature
prefix check, and a recipe smoke check with equal HB25 coefficients. The recipe
smoke executes real worker fit dispatch with synthetic cached inputs, checks the
installed HB25 coefficients against the baseline fitter, and stops before replay.

```text
uv run pytest tests/test_tox.py tests/test_tox2.py -q
12 passed, 1 warning in 6.73s

uv run pytest tests/test_tox.py tests/test_tox2.py tests/test_evaluation.py -q
27 passed, 1 warning, 7 subtests passed in 27.91s
```

The expanded suite preceded the final test-only changes for fresh online history
and worker recipe dispatch. The final targeted suite includes those changes.
The warning is the existing Dash plugin's deprecated pytest hook declaration.
The native build and explicit `simulator._engine_native` assertion passed.
Source checks confirmed unchanged v1 source, HB25 features and TOX-B policy, and
allowlisted strategy imports. `git diff --check` passed.

Setup used `UV_CACHE_DIR=/tmp/tox2-uv-cache`. The requested hard link crossed
filesystems, so the snapshot was copied. Dependency download required network
access; pytest and pytest-subtests were installed into the virtual environment.
`uptime` was checked before replays (load averages below 12); the visible process
listing had fewer than 12 heavy processes. This container cannot establish a
complete host-wide process count. Fits used one BLAS/OMP thread.

Reproduce the train-only byproduct from the repository root:

```text
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run python -m research.r2_toxicity_model_20261107.tox2_fit_folds
```

No `experiment.py run`, registration, campaign-state edit, submission, merge or
push was performed. The results do not establish out-of-sample prediction quality
or trading profitability.

Feature order for all coefficient vectors:
`pv10, am10, sm10, ltc, fimb, spr, lq, s2, sqi, nqd, sqi_nqd, ljmp, ldep, dlq`.
Full precision, transforms, intercepts and fold boundaries are in `tox2_fits.json`.

| Fold | Events | Standardized coefficients (14) | tau | p_vol | Weighted R² | Spearman |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| 1 | 10776 | `0.146648, -0.015743, 0.058613, 0.048711, 0.155058, -0.191696, -0.224486, 0.199539, -0.045905, -0.051595, -0.138563, -0.026084, -0.016389, 0.093785` | 0.228490 | 0.229861 | 0.048828 | 0.178674 |
| 2 | 14476 | `0.059695, -0.011901, 0.178934, 0.021573, 0.132609, -0.114179, -0.295302, 0.118945, -0.073885, -0.038680, -0.142881, -0.016626, 0.004772, 0.099602` | 0.245434 | 0.217250 | 0.050468 | 0.175040 |
| 3 | 18451 | `0.126152, -0.020471, 0.064491, 0.026739, 0.136323, -0.211815, -0.276271, 0.235582, -0.081569, -0.028813, -0.137193, 0.014709, -0.066613, 0.075296` | 0.244050 | 0.276630 | 0.042178 | 0.141426 |
| 4 | 22235 | `0.110501, 0.008223, 0.017604, 0.024155, 0.147307, -0.194655, -0.324337, 0.214119, -0.109885, -0.020484, -0.131023, 0.026804, -0.024866, 0.096956` | 0.247539 | 0.276627 | 0.039760 | 0.145169 |
| 5 | 25876 | `0.124030, -0.004170, -0.034853, 0.024903, 0.150930, -0.179245, -0.308500, 0.195757, -0.102467, -0.020751, -0.125303, 0.029983, -0.025738, 0.090015` | 0.241648 | 0.259332 | 0.039649 | 0.151447 |
