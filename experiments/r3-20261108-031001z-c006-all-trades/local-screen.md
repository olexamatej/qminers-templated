Dataset 1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15; expanding-walk-forward-v1; train-only, reset account per fold.
Baseline: 20261108T031944781182Z-23a087ceb9b8. Historical single-window PnL is not comparable.

| Candidate | Fit | Total PnL | Δ baseline | PnL/s | Worst fold | Penalty |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| r3-20261108-031001z-c006-all-trades-baseline | hb25-ols-v1 | 194619 | +0 | 86.497 | 26364 | 410.47 |
| r3-20261108-031001z-c006-all-trades-C001 | hb25-all-trades-ols-v1 | 194798 | +179 | 86.577 | 26601 | 460.47 |

r3-20261108-031001z-c006-all-trades-baseline · Paired fold deltas: 1: +0, 2: +0, 3: +0, 4: +0, 5: +0
r3-20261108-031001z-c006-all-trades-C001 · Paired fold deltas: 1: -185, 2: -144, 3: -233, 4: +237, 5: +504
    paired blocks: Δ +179, t +0.14, 95% CI [-2349, +2707], detectable ≈ 2580

Paired blocks difference the saved 1 s PnL curves; |t| < 2 means the change is inside the noise of this train sample. Details: python experiment.py paired <run> --baseline <run>.

Paired: 20261108T032230344895Z-99406cc293d3 − baseline 20261108T031944781182Z-23a087ceb9b8
Δ +179, t +0.14, 95% CI [-2349, +2707], detectable ≈ 2580
SE by block length: 30s 1290, 60s 1137, 150s 996 (largest is used)
Blocks (30s): 75; positive share 23%; Δ without 3 largest |blocks| -319; top-3 positive blocks = 783% of Δ
Fold deltas: 1: -185, 2: -144, 3: -233, 4: +237, 5: +504
Regimes: calm +60 (t +0.09, 45 blocks); volatile +119 (t +0.11, 30 blocks) — 30 s block mean |Δmid| per second ≥ q0.6 of scored blocks (retrospective, diagnostic only)
Worst blocks: F5 [3270.0, 3299.0] s -643, F4 [2910.0, 2939.0] s -236, F5 [3570.0, 3599.994] s -236
Best blocks: F5 [3510.0, 3539.0] s +854, F5 [3360.0, 3389.0] s +287, F4 [3030.0, 3059.0] s +260
Verdict: indistinguishable from noise at this sample size (|t| < 2). Changes smaller than ≈2580 cannot be resolved by train PnL; use a lower-variance diagnostic (python experiment.py explain) or a stronger mechanism.
