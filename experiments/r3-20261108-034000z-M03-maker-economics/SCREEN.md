Dataset 1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15; expanding-walk-forward-v1; train-only, reset account per fold.
Baseline: 20261108T034212496052Z-47858e12c063. Historical single-window PnL is not comparable.

| Candidate | Fit | Total PnL | Δ baseline | PnL/s | Worst fold | Penalty |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| r3-20261108-034000z-M03-maker-economics-parent | maker-value-v1 | 217913 | +0 | 96.850 | 27277 | 350 |
| r3-20261108-034000z-M03-maker-economics-M00 | maker-value-v1 | 217913 | +0 | 96.850 | 27277 | 350 |
| r3-20261108-034000z-M03-maker-economics-M01-v2 | maker-value-v1 | 214946 | -2967 | 95.532 | 21760 | 700 |
| r3-20261108-034000z-M03-maker-economics-M02-v2 | maker-value-v1 | 213131 | -4782 | 94.725 | 20802 | 800 |

r3-20261108-034000z-M03-maker-economics-parent · Paired fold deltas: 1: +0, 2: +0, 3: +0, 4: +0, 5: +0
r3-20261108-034000z-M03-maker-economics-M00 · Paired fold deltas: 1: +0, 2: +0, 3: +0, 4: +0, 5: +0
    paired blocks: Δ +0; identical PnL paths
r3-20261108-034000z-M03-maker-economics-M01-v2 · Paired fold deltas: 1: -5517, 2: -1363, 3: +8582, 4: -857, 5: -3812
    paired blocks: Δ -2967, t -0.22, 95% CI [-29091, +23157], detectable ≈ 26657
r3-20261108-034000z-M03-maker-economics-M02-v2 · Paired fold deltas: 1: -6475, 2: -2696, 3: +8267, 4: -10, 5: -3868
    paired blocks: Δ -4782, t -0.36, 95% CI [-30654, +21090], detectable ≈ 26400

Paired blocks difference the saved 1 s PnL curves; |t| < 2 means the change is inside the noise of this train sample. Details: python experiment.py paired <run> --baseline <run>.

OFF exact fold metrics and PnL curves: PASS.

M00
Paired: 20261108T034212509900Z-690d1102d052 − baseline 20261108T034212496052Z-47858e12c063
Δ +0; identical PnL paths
SE by block length: 30s 0, 60s 0, 150s 0 (largest is used)
Blocks (30s): 75; positive share 0%; Δ without 3 largest |blocks| +0
Fold deltas: 1: +0, 2: +0, 3: +0, 4: +0, 5: +0
Regimes: calm +0; volatile +0 — 30 s block mean |Δmid| per second ≥ q0.6 of scored blocks (retrospective, diagnostic only)
Worst blocks: F1 [1350.001, 1379.001] s +0, F1 [1380.001, 1409.001] s +0, F1 [1410.001, 1439.001] s +0
Best blocks: F5 [3570.0, 3599.994] s +0, F5 [3540.0, 3569.0] s +0, F5 [3510.0, 3539.0] s +0

M01
Paired: 20261108T034608016267Z-65f95da67440 − baseline 20261108T034212496052Z-47858e12c063
Δ -2967, t -0.22, 95% CI [-29091, +23157], detectable ≈ 26657
SE by block length: 30s 12823, 60s 12931, 150s 13329 (largest is used)
Blocks (30s): 75; positive share 15%; Δ without 3 largest |blocks| +901
Fold deltas: 1: -5517, 2: -1363, 3: +8582, 4: -857, 5: -3812
Regimes: calm -1275 (t -1.19, 45 blocks); volatile -1692 (t -0.13, 30 blocks) — 30 s block mean |Δmid| per second ≥ q0.6 of scored blocks (retrospective, diagnostic only)
Worst blocks: F1 [1350.001, 1379.001] s -6326, F5 [3180.0, 3209.0] s -6124, F2 [1980.001, 2009.001] s -1348
Best blocks: F3 [2610.0, 2639.0] s +8582, F5 [3390.0, 3419.0] s +2649, F4 [2850.0, 2879.0] s +991
Verdict: indistinguishable from noise at this sample size (|t| < 2). Changes smaller than ≈26657 cannot be resolved by train PnL; use a lower-variance diagnostic (python experiment.py explain) or a stronger mechanism.

M02
Paired: 20261108T034608001900Z-bb81dfe5afb7 − baseline 20261108T034212496052Z-47858e12c063
Δ -4782, t -0.36, 95% CI [-30654, +21090], detectable ≈ 26400
SE by block length: 30s 13073, 60s 13200, 150s 13197 (largest is used)
Blocks (30s): 75; positive share 24%; Δ without 3 largest |blocks| -917
Fold deltas: 1: -6475, 2: -2696, 3: +8267, 4: -10, 5: -3868
Regimes: calm -2872 (t -2.18, 45 blocks); volatile -1910 (t -0.15, 30 blocks) — 30 s block mean |Δmid| per second ≥ q0.6 of scored blocks (retrospective, diagnostic only)
Worst blocks: F1 [1350.001, 1379.001] s -6326, F5 [3180.0, 3209.0] s -6313, F2 [1980.001, 2009.001] s -1291
Best blocks: F3 [2610.0, 2639.0] s +8774, F5 [3390.0, 3419.0] s +2609, F4 [2850.0, 2879.0] s +1149
Verdict: indistinguishable from noise at this sample size (|t| < 2). Changes smaller than ≈26400 cannot be resolved by train PnL; use a lower-variance diagnostic (python experiment.py explain) or a stronger mechanism.
