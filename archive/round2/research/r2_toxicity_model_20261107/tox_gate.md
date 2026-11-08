# Offline TOX gate (hypothesis revision 4): result

Run by Dominik Huml / claude-opus-5-5 / high (review sub-agent). Worktree `t3-b6d3a241`, merged lead `research/r2-toxicity-model` at `4ceb64ea`.
Offline only: no runner run, no registration, R2 train only (< 3600000000 µs), read-only logs. Markouts are not PnL.

**Gate verdict (registered rule, `hypothesis-r4.json`, unchanged): FAIL.** No v2 arm passes. Per the rule: no TOX WF run; D1 closes as "toxicity ranking not demonstrated". No v1 arm passes either.

Registered rule (verbatim): "Gate passes for an arm only if model-minus-pv10 90% CI > 0 in F4 AND in F5 for BOTH TSL0 and VOL21 fills."

## Pass/fail per arm

Statistic: Spearman(model score, toxicity) − Spearman(pv10, toxicity).

- Toxicity is the realized 1 s maker loss per lot (+ = loss) on the market-only mid in our replay; the same sign is used for both terms.
- Population: TSL0 / VOL21 refit **spread==1 at-touch passive maker fills**, with spread and touch taken at the last pure-market callback before the fill and 1 s horizon inside the fold.
- 90 % CI: paired block bootstrap, 60 s blocks, 2000 resamples, deterministic seeds. Only 8 blocks per fold (450 s folds), so CIs are coarse.
- The column "Δ excl. first 10 s" is a sensitivity check that drops the first 10 s of each fold.

| Label | Features | Policy | Fold | n | ρ model | ρ pv10 | Δ | 90 % CI | fold pass | Δ excl. first 10 s |
|---|---|---|---|---:|---:|---:|---:|---|---|---:|
| L1 | v1 | TSL0 | F4 | 902 | +0.001 | −0.018 | +0.019 | [−0.064, +0.124] | no | +0.018 |
| L1 | v2 | TSL0 | F4 | 902 | +0.012 | −0.018 | +0.030 | [−0.048, +0.124] | no | +0.031 |
| L2 | v1 | TSL0 | F4 | 902 | +0.017 | −0.018 | +0.035 | [−0.058, +0.148] | no | +0.037 |
| L2 | v2 | TSL0 | F4 | 902 | +0.027 | −0.018 | +0.045 | [−0.049, +0.165] | no | +0.050 |
| L1 | v1 | TSL0 | F5 | 988 | +0.039 | +0.044 | −0.005 | [−0.084, +0.090] | no | +0.005 |
| L1 | v2 | TSL0 | F5 | 988 | +0.017 | +0.044 | −0.027 | [−0.089, +0.059] | no | −0.020 |
| L2 | v1 | TSL0 | F5 | 988 | +0.046 | +0.044 | +0.002 | [−0.082, +0.106] | no | +0.013 |
| L2 | v2 | TSL0 | F5 | 988 | +0.029 | +0.044 | −0.015 | [−0.085, +0.086] | no | −0.008 |
| L1 | v1 | VOL21 | F4 | 774 | +0.030 | +0.001 | +0.029 | [−0.057, +0.143] | no | +0.027 |
| L1 | v2 | VOL21 | F4 | 774 | +0.044 | +0.001 | +0.042 | [−0.039, +0.148] | no | +0.043 |
| L2 | v1 | VOL21 | F4 | 774 | +0.040 | +0.001 | +0.038 | [−0.055, +0.160] | no | +0.040 |
| L2 | v2 | VOL21 | F4 | 774 | +0.056 | +0.001 | +0.054 | [−0.042, +0.180] | no | +0.060 |
| L1 | v1 | VOL21 | F5 | 889 | +0.041 | +0.023 | +0.018 | [−0.068, +0.118] | no | +0.030 |
| L1 | v2 | VOL21 | F5 | 889 | −0.005 | +0.023 | −0.027 | [−0.105, +0.066] | no | −0.020 |
| L2 | v1 | VOL21 | F5 | 889 | +0.045 | +0.023 | +0.023 | [−0.074, +0.129] | no | +0.035 |
| L2 | v2 | VOL21 | F5 | 889 | +0.006 | +0.023 | −0.017 | [−0.102, +0.098] | no | −0.009 |

Arm pass: L1|v1 no, L1|v2 no, L2|v1 no, L2|v2 no.

The v2 point estimates are **negative in F5** for both policies and both labels. The fail therefore doesn't depend on the coarse 8-block CI. All |ρ| ≤ 0.056.

## Role split (descriptive only, not part of the gate; v2 arms)

| Policy | Fold | Role | n | lot-weighted mean tox | ρ L1v2 / L2v2 | ρ pv10 |
|---|---|---|---:|---:|---|---:|
| TSL0 | F4 | increase / reduce+flip | 275 / 627 | −0.109 / −0.261 | −0.019, −0.005 / +0.026, +0.041 | 0.000 / −0.029 |
| TSL0 | F5 | increase / reduce+flip | 338 / 650 | −0.052 / −0.213 | +0.032, +0.059 / +0.002, +0.006 | +0.065 / +0.036 |
| VOL21 | F4 | increase / reduce+flip | 226 / 548 | −0.080 / −0.228 | +0.034, +0.044 / +0.053, +0.066 | −0.003 / +0.002 |
| VOL21 | F5 | increase / reduce+flip | 311 / 578 | −0.069 / −0.204 | −0.014, +0.011 / −0.009, −0.007 | +0.010 / +0.027 |

Every role-split CI contains 0. Full rows are in `tox_gate.json` → `role_split_descriptive`.

## Fits (ridge exactly as `experiment_tools/tox.py`)

The ridge uses weighted standardization, a weighted-mean intercept and α=1 on standardized coefficients. Each fit uses events with `t_k+1s <` the fold start and `t_{k-1}−10s ≥ 67`.

| Arm | Events F4 / F5 | In-sample weighted R² F4 / F5 |
|---|---|---|
| L1 v1 | 22235 / 25876 | 0.029 / 0.029 |
| L1 v2 | 22235 / 25876 | 0.040 / 0.040 |
| L2 v1 | 18778 / 22149 (spread==1 only) | 0.032 / 0.034 |
| L2 v2 | 18778 / 22149 (spread==1 only) | 0.045 / 0.046 |

- Under L2, `spr`/`s2` are constant, so their coefficients are 0.
- Largest L2v2 standardized coefficients: `fimb` +0.17, `sqi_nqd` −0.13, `dlq` +0.07.
- `sqi` is **negative** in all fits (L1 −0.11, L2 −0.04). Possibly a conditional effect via `lq`; worth comparing with Sol-TOX2's signs.

## Verification

- **Exact match with the lead's v1 implementation:** my independent v1 features, L1 labels and weights are identical to `experiment_tools/tox.build`. On both prefixes the maximum absolute differences are 0.0 and the event counts match. My ridge reproduces `tox_fits.json` folds 4 and 5 exactly (coefficient and intercept difference 0.0).
- **Fill inputs:** fills come from the lead refit logs (`/home/dev/.t3/r2-refit-logs-20261107/{tsl0,vol21}-f{4,5}/fills.csv`). They are byte-equal on (t, side, price, qty, kind, inv_before) to this worktree's replays. Those replays reproduce the WF fold PnLs and supply order IDs, used for maker/taker attribution via the trade log; all matches were consumed.
- **v2 features** were implemented independently from the market rows (`proxy_market.py`, the same 11 hb25 columns). Per-fold summary statistics are in `tox_gate_feature_stats.json`:
  - fit events per label and prefix, with mean, std, weighted mean and quantiles 0/1/25/50/75/99/100;
  - scored fills per policy and fold.
  - Example (L1, F4 prefix, unweighted mean / std): sqi 0.0112 / 0.635, nqd 0.186 / 0.389, sqi_nqd −0.0005 / 0.174, ljmp 3.824 / 0.731, ldep 8.141 / 0.799, dlq −0.008 / 2.07.

**My definition choices**, where the README is not explicit (compare them with Sol-TOX2):

| Feature | Definition used here |
|---|---|
| `qi` | `(bq−aq)/(bq+aq)` |
| `ni` | `(nb−na)/(nb+na)`, at state k−1 |
| `nqd` | `1[ni·qi < 0]` (0 if either is 0) |
| `ljmp` | `|Δmid| ≥ 5` ticks between consecutive market callbacks, at or before k−1; 60 s if none in history |
| `ldep` | `log1p(bq+aq+bq2+aq2)` |
| `dlq` | `lq(k−1) − lq(last callback ≤ t_{k−1} − 1 s)`, with `lq = log1p(maker-side touch queue)` at each time's own touch, so a touch change counts as a queue change |

## Files

| File | What it does |
|---|---|
| `tox_gate.py` | Gate computation. |
| `tox_gate.json` | Arms, role split, fits, cross-check, verdict. |
| `tox_gate_feature_stats.json` | Per-feature stats. |

Inputs are `logs/toxval/` (gitignored; rebuilt with `proxy_market.py` / `proxy_replay.py`).
