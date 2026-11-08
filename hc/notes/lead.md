# R4 hill-climb campaign — lead log

Lead: Dominik Huml session · `claude-opus-5-5` · xhigh. Base `strategies/baseline.py` (sha256 9a02addf…, C006 + jump rider), full public R4 = train (AGENTS.md). Reference run copied from `logs/evaluations/baseline-round4-20261108T061149Z/replay` (PnL 1,096,243.72), never rerun; R3 reference `hc/runs/r3/baseline` measured once by the harness.

## Harness
`hc/hc.py` (make / run / measure / batch / table). Full continuous replay through `python -m simulator.main --no-logs`, global flock slots, paired 60 s blocks against the reference. Pre-registered rule: PASS = d>0, t≥2.5, both halves >0, top block <50 % of d, dPenalty<1000, CPU ratio<1.2; LEAN = d>0, t≥1.5, both halves >0. Control parity: `control` (byte copy of baseline) d = 0.00; `exec_off` pnl.csv byte-identical. CPU timing (process rusage) added at 07:08 UTC; earlier rows carry wall time under load (x1.5–1.9 for the control itself) and their wall criterion is ignored.

## Results (07:30 UTC)
- Wave A (`hc/specs/wave_a.txt`): 33/54 measured, then paused at 07:19 on the manager's slot re-allocation (21 MM/take variants pending; resume with `hc.py batch hc/specs/wave_a.txt`, cached runs are reused). Manager: no further parameter waves.
- 0 PASS. Variants with paired t ≥ 2 on R4, with R3 guard:

| variant | R4 d | R4 t | R3 d | R3 t | note |
|---|---:|---:|---:|---:|---|
| `VT_COOL_US=20_000` (vt_cool20 = exec_vtc20) | +2,197 | 2.46 | +3,861 | 2.81 | 5/5 segs both tapes; mechanism: faster same-sign follow-up take in vol after a partial flip (EXEC lane) |
| `CHASE=1, CHASE_TH=0.5` (exec_cv_th5) | +2,308 | 2.36 | +3,758 | 2.49 | same effect as vt_cool20 (block corr 0.94); not additive (combined +2,331) |
| `FAIR_K=0.3` (fk03) | +3,045 | 2.02 | +2,905 | 1.76 | 5/5 segs R4, 4/5 R3 |

- Strong rejections (t ≤ −2): VT_TSL_US 50 ms −125.8k (t −5.2), TAKE_MAX 100 −45.2k, VT_MAX 100 −25.7k, FV_WEIGHT 0.25 −25.3k, OPPQ_LO 100 −19.8k, VT_OPPQ 100 −18.3k, R3_WEIGHT 0.75 −18.1k, VG_WIN 10 s −10.6k, VT_COOL 150 ms −7.5k, EDGE_INC 0.3 −1.6k. VT_TH 0.7 −2.2k (t −0.4) completes the two-sided VT_TH optimum.
- No-ops (d = 0): RIDE_MIN_SPREAD 2, RIDE_SLIP 4, RIDE_CONFIRM 3, RIDE_COOLDOWN 100 ms, RIDE_TIMEOUT 300 ms.
- RIDE_TARGET 200: +21.8k, t 1.47, dPenalty +8.9k, top block 0.60 → FAIL; rider oversize is owned by the design thread / Padias jump_rider_v1 (manager decision).
- Lanes: INFO gate FAIL (no feature adds ≥0.03 IC at 0.2 s; notes/info.md). EXEC: only VT_COOL 20 ms is real (notes/exec.md). DORMANT cancelled by the manager, 5 rows all FAIL (notes/dormant.md). PERF: perf_v2 full-tape byte-identical, perf_v3 −33 % slice time, byte-identical on the slice only (notes/perf.md); runtime is not a risk at 137 s CPU / 6000 s.

## Round B rule (manager, approved by Dominik)
Base chosen by Dominik and the design thread (A = baseline_ctfv, or B/M = + rider oversize + EXIT_GUARD). Add only components with R4 t ≥ 2 and R3 Δ ≥ −0.5 %: currently `VT_COOL_US=20_000` and `FAIR_K=0.3`. Freeze 09:30 UTC. No Arena submission without Dominik's explicit OK.
