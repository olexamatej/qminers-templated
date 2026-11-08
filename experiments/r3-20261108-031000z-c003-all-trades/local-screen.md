Dataset 1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15; expanding-walk-forward-v1; train-only, reset account per fold.
Baseline: 20261108T031944794707Z-a26e157acbcb. Historical single-window PnL is not comparable.

| Candidate | Fit | Total PnL | Δ baseline | PnL/s | Worst fold | Penalty |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| r3-20261108-031000z-c003-all-trades-baseline | hb25-ols-v1 | 194340 | +0 | 86.373 | 26417 | 410.47 |
| r3-20261108-031000z-c003-all-trades-C001 | hb25-all-trades-ols-v1 | 195389 | +1049 | 86.839 | 26677 | 460.47 |

r3-20261108-031000z-c003-all-trades-baseline · Paired fold deltas: 1: +0, 2: +0, 3: +0, 4: +0, 5: +0
r3-20261108-031000z-c003-all-trades-C001 · Paired fold deltas: 1: +151, 2: +101, 3: -8, 4: +260, 5: +545
    paired blocks: Δ +1049, t +0.82, 95% CI [-1451, +3549], detectable ≈ 2551

Paired blocks difference the saved 1 s PnL curves; |t| < 2 means the change is inside the noise of this train sample. Details: python experiment.py paired <run> --baseline <run>.

Paired: 20261108T032151840118Z-b932d9b73848 − baseline 20261108T031944794707Z-a26e157acbcb
Δ +1049, t +0.82, 95% CI [-1451, +3549], detectable ≈ 2551
SE by block length: 30s 1276, 60s 1238, 150s 1241 (largest is used)
Blocks (30s): 75; positive share 16%; Δ without 3 largest |blocks| +1; top-3 positive blocks = 155% of Δ
Fold deltas: 1: +151, 2: +101, 3: -8, 4: +260, 5: +545
Regimes: calm +254 (t +0.60, 45 blocks); volatile +795 (t +0.66, 30 blocks) — 30 s block mean |Δmid| per second ≥ q0.6 of scored blocks (retrospective, diagnostic only)
Worst blocks: F5 [3390.0, 3419.0] s -375, F3 [2520.0, 2549.0] s -200, F5 [3300.0, 3329.0] s -200
Best blocks: F5 [3510.0, 3539.0] s +1023, F3 [2460.0, 2489.0] s +400, F4 [2730.0, 2759.0] s +200
Verdict: indistinguishable from noise at this sample size (|t| < 2). Changes smaller than ≈2551 cannot be resolved by train PnL; use a lower-variance diagnostic (python experiment.py explain) or a stronger mechanism.
