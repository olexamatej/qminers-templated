# Cross-round fit recipes for C003's forecast (Padias / claude-opus-5-5 / effort unconfirmed, 2026-11-08)

Question for R4 day zero: which coefficient recipe transfers best to an unseen round? Should we keep C003's weights,
fit on the latest round, or pool every round?

`scripts/fit.py` builds the HB25 features and the 1.005 s label with `experiment_tools/hb25.prepare` on R1 and R2 (archived, full
tape) and on R3 train `[0, 3600 s)`. It fits OLS per recipe with the per-round target demeaned. `c003_<recipe>.py` is C003 with only
`COEF` and `INTERCEPT` replaced. Every other parameter stays C003's, tuned on R3 with the original weights. Continuous
native replays: R1 and R2 full tape (historical, archived), R3 train only. Raw numbers: `results.txt` (PnL, penalty).

Provenance note: C003's weights (`orig`) come from the Round 2 HB5 candidate. The source comment says "fit on Round 1 train [0, 4740 s)",
but that fit does not reproduce them (`r1` differs, e.g. first coefficient −0.08 vs −0.50).

| recipe | fit data | R1 | R2 | R3 train |
| --- | --- | ---: | ---: | ---: |
| orig | C003 as is | 496 309 | 419 908 | **330 085** |
| r1 | R1 train | *546 997* | 385 218 | 287 631 |
| r2 | R2 | 491 541 | *419 096* | 312 475 |
| r3 | R3 train | 399 614 | 366 012 | *309 547* |
| r12 | R1 + R2 | *518 624* | *432 094* | 326 998 |
| r13 | R1 + R3 | *474 505* | 385 701 | *324 088* |
| r23 | R2 + R3 | 445 485 | *390 775* | *308 375* |
| r123 | all | *486 973* | *408 374* | *329 965* |

Italics = the test round is in the fit. Out-of-sample comparison (pooled pair vs. the two single rounds):

| test round | pooled | singles |
| --- | ---: | ---: |
| R3 | r12 326 998 | r1 287 631, r2 312 475 |
| R2 | r13 385 701 | r1 385 218, r3 366 012 |
| R1 | r23 445 485 | r2 491 541, r3 399 614 |

Observations:
- Pooling two rounds beats the average single round on every test round (+27k R3, +10k R2, 0 R1). It beats the best single round only on R3, and on R1 it loses to R2 by 46k.
- R3-fitted weights transfer worst on both other rounds, and on R3 itself they are worse in sample (309.5k) than `orig` (330.1k) or `r12` (327.0k). The OLS 1 s mid
  objective is not aligned with trading PnL, so an in-round refit adds noise. This matches the R3 sprint finding that the per-fold refit lost to fixed weights.
- `orig` is never far from the best out-of-sample result. It is best on R3 (with home advantage: C003's other parameters were tuned with it) and best on R2, which may not be
  out of sample.

**Decision for R4: keep C003's weights and do not refit them on the R4 prefix.** If a refit is wanted, pool all rounds (r123 ≈ orig on R3,
−3 % on R2, −2 % on R1) rather than fitting on R4 alone. Treat any R4-only refit in `sprint/r4/bootstrap.sh` as a diagnostic, not a candidate.
