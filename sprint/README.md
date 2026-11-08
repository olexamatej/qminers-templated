# R3 sprint 2026-11-08 (lite process)

Member: Dominik Huml. Lead: claude-opus-5-5 (high). Workers: gpt-6.1-sol (high).
Dataset R3 `1021586b…`, train only `[0,3600)` s (`data/round3_train.csv`, 1 439 836 events, cut from `data/round3.csv`). Validation/test closed.

Screening = one continuous native replay of train; gate before validation = 5-fold expanding WF.
Accept rule (fixed before measuring): beat r2-regime in BOTH train halves, penalty not growing, disabled overlay reproduces baseline exactly.

## Baselines (continuous train replay, native)

| model | PnL | H1 [0,1800) | H2 [1800,3600) | losing 25 s windows | calm | volatile |
|---|---:|---:|---:|---:|---:|---:|
| r2-regime (`strategies/hybrid_mm_r2_regime.py`) | 316 057.17 | 137 383 | 178 674 | 5/144 | 87 223 | 228 834 |
| bo0036 (R2 final) | 250 665.00 | 97 626 | 153 039 | 25 | 45 422 | 205 243 |
| ifj (`strategies/insert_fair_mm.py`) | 216 231.29 | 76 539 | 139 693 | 36 | 31 937 | 184 294 |

All three sit at |inventory| = 100 most of the time (q50 = 100).
