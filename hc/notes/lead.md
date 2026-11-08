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

## Round B (07:45–07:55 UTC) — base B = `strategies/ctfv_jump_rider_t1000.py` (Dominik's choice; sha256 fe9c37a1…)
References: R4 1,228,398.69 (design-thread run, copied), R3 603,504.46. All deltas paired against `B_off` (byte copy of the base).

| variant | R4 Δ | R4 t | R4 segs+ | R3 Δ | R3 t | R3 segs+ | dPenalty R4 |
|---|---:|---:|---:|---:|---:|---:|---:|
| B_off (parity vs base run) | 0.00 | – | – | ref | – | – | 0 |
| B_vtc20 `VT_COOL_US=20_000` | +3,126 | 2.53 | 5/5 | +3,401 | 2.60 | 5/5 | 0 |
| B_fk03 `FAIR_K=0.3` | +3,278 | 1.73 | 4/5 | +2,649 | 1.83 | 5/5 | +150 |
| **B_both** VT_COOL + FAIR_K | **+6,551** | **3.00** | 5/5 | **+6,050** | **3.12** | 5/5 | +150 |
| B_chase_off (parity, CHASE ported as flag on B) | 0.00 | – | – | – | – | – | 0 |
| B_chase `CHASE=1, CHASE_TH=0.5` | +2,774 | 2.11 | 4/5 | +3,627 | 2.30 | 5/5 | 0 |
| B_all VT_COOL + FAIR_K + CHASE | +6,583 | 2.96 | 5/5 | +6,740 | 3.22 | 5/5 | +100 |
| B_all vs B_both (CHASE increment) | +32 | 0.09 | 4/5 | +690 | 0.96 | 4/5 | −50 |

- JUMP lane delivered no qualifying fix (`RIDE_OWNFILL` 9/14 decisive vs 16/18 for the current rider); `jumpB_on` was stopped unmeasured to free slots.
- CPU ratios are unreliable under load (the B_chase_off control reads x1.09; R3 rows up to x1.34) and are not used for the decision.
- Slot incident: killing `flock` holders left their `sleep` children holding the locks, so round B ran on one slot for ~15 min (07:31–07:47); fixed by killing the `sleep 9000` children.

**Winner: B_both** → `strategies/ctfv_jump_rider_t1000_vtc20_fk03.py` (byte copy of `hc/v/B_both.py`, sha256 bb83b673…). Both components met the round-B rule as registered (VT_COOL R4 t 2.46/2.53, R3 +0.65 %/+0.56 %; FAIR_K screened at R4 t 2.02 with R3 guard +0.48 %, Dominik's explicit inclusion condition); the combination is PASS on both tapes. CHASE is excluded: it is the same effect as VT_COOL (block corr 0.94 on the baseline) and adds +32 (t 0.09) on R4 over B_both, so it would add new code without a measurable gain. Expected size: +0.5 % on R4, +1.0 % on R3 — small, consistent, not a regime bet.

## Post-freeze check: Matyas's `fair_value_rider` (remote f77774722, 08:00 UTC)
Measured unchanged from its saved R4 curve (no rerun) and one R3 run through the harness.
- R4 (in-sample: its order-placement forecast and the retuned EDGE_INC/EDGE_RED/TAKE_TH were fitted on the full R4 tape per its docstring): 1,264,598.70; vs B_both +29,649 (t 3.27, 5/5 segs); vs B_off +36,200 (t 4.03).
- R3 (out-of-sample): 597,426.01; vs B_both −12,128 (t −1.43, 1/5 segs); vs B_off −6,078 (t −0.74, 2/5); vs baseline −1,246.
- Reading: fails the round-B R3 guard (≥ −0.5 % vs B_off). Its R4 edge cannot be separated from in-sample fit without a split-half refit (fit 0–3000 s, test 3000–6000 s). The frozen candidate stays B_both unless that check shows the gain out of sample.
