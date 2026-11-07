# D1 implementation evidence

Implemented by Dominik Huml / gpt-6.1-sol / low on 2026-11-07.
Worktree: `/home/dev/.t3/worktrees/qminers-templated/t3-370dfc14`.
Branch: `t3/implement-d1-toxicity-model`, based on `bab68cf4091cff83eeb81186b6ac7e59448bef7d`.

The implementation follows the D1 specification and the lead’s revision 2 amendment.
Feature order: `pv10, am10, sm10, ltc, fimb, spr, lq, s2`.
The combined recipe preserves HB25 extraction, feature computation and OLS fitting;
its additional ridge fit reads the same market cache. The strategy has independent
10-second mid/path and 1-second trade-flow deques, with no numpy in its toxicity path.
TOX_MODE=0 preserves the parent; TOX-A replaces VOL widening; TOX-B takes the maximum
of VOL widening and the capped continuous toxicity increment.

Verification used examples, independent expected labels/boundaries, online/offline
agreement on synthetic and real callbacks, future-data mutation, and a native
1800–1860 second replay. These are implementation checks, not evidence of profitability.
No experiment runs, candidate/hypothesis registrations, validation/test replays or submissions were performed.
The fit byproduct prepared the market cache once through the last training cutoff
(3150000008 us); after the amendment, it reused that unchanged cache.
Seven-feature fits had already completed before the amendment arrived in this worktree;
`tox_fits_7feature_superseded.json` retains them solely as superseded diagnostic evidence.
The current eight-feature results are in `tox_fits.json`.

Actual test output:

```text
uv run pytest tests/test_tox.py -q
7 passed, 1 warning in 3.40s

uv run pytest tests -q -k "evaluation or walk or experiment"
62 passed, 182 deselected, 1 warning, 21 subtests passed in 98.64s (0:01:38)
```

The warning comes from the existing Dash pytest plugin’s deprecated hook declaration.
Native build and explicit native-backend assertion passed. `git diff --check` passed.
Commands used `UV_CACHE_DIR=/tmp/tox-uv-cache`; fitting used one BLAS/OMP thread.
The prescribed hard link crossed filesystem boundaries, so the local snapshot is a copy.
The default uv cache was read-only; dependencies were downloaded into the temporary cache.
The visible process check showed fewer than 12 heavy processes; no parallel search was started.

Interpretations of unspecified details:

- Scaling uses volume-weighted population mean and standard deviation; constant columns use sd=1.
- `coef` and `standardized_coefs` both describe the standardized inputs used online; intercept is the weighted target mean.
- The weighted quantile is the first sorted prediction whose cumulative weight reaches `(1-p_vol)*sum(w)`; strict `>` means ties need not exactly match activation share.
- Rank correlation is ordinary Spearman correlation (the specification explicitly weights R², but does not specify a weighted rank statistic).
- `t` contains the aggressor callback timestamp, with ask-maker then bid-maker ordering when both sides trade.
- The initial valid callback anchors last-mid-change time; warmup prevents it from creating eligible events immediately.
- The recipe supports the specified expanding R2 prefix; it rejects non-prefix or disjoint training intervals.

Per-fold results (standardized coefficients in the feature order above):

| Fold | Events | Standardized coefficients | tau | p_vol | Weighted R² | Spearman |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| 1 | 10776 | `0.175324, 0.007416, 0.057517, 0.027389, 0.157746, -0.186489, -0.116772, 0.189918` | 0.198052 | 0.229861 | 0.036403 | 0.147167 |
| 2 | 14476 | `0.056894, 0.024318, 0.179644, -0.003221, 0.132584, -0.098647, -0.155260, 0.105700` | 0.214719 | 0.217250 | 0.037505 | 0.144605 |
| 3 | 18451 | `0.138901, 0.001612, 0.065387, -0.014479, 0.134196, -0.188336, -0.170982, 0.221146` | 0.225497 | 0.276630 | 0.031046 | 0.116884 |
| 4 | 22235 | `0.125670, 0.019904, 0.017405, -0.015953, 0.144393, -0.171224, -0.167743, 0.197448` | 0.230653 | 0.276627 | 0.028802 | 0.125566 |
| 5 | 25876 | `0.142554, -0.001029, -0.035095, -0.011538, 0.148253, -0.158940, -0.163453, 0.182232` | 0.223151 | 0.259332 | 0.029034 | 0.132726 |
