# PERF: behaviour-identical strategy optimization

Attribution: member Dominik Huml; model gpt-6.1-sol; reasoning effort medium.

Baseline SHA-256: `9a02addf106f326a2a93847ad778714fa33e34aece0450bbef4ce80b76a0233f`. Baseline full replay was not rerun. No commits, pushes, submissions or edits to baseline/harness/other lanes.

## Implementation

- `hc/v/perf_v1.py`: share the sorted new-order scan between R3/FV when ID cursors agree; skip zero cancellation contributions before filled-quantity lookup. Integer subtraction order and all floating-point contribution/update orders remain unchanged.
- `hc/v/perf_v2.py`: additionally cache parsed book sides while their ordered immutable public views compare equal.
- `hc/v/perf_v3.py`: additionally skip cancellation scanning on unchanged sides; changed sides are processed bids then asks.

## Slice verification and profiling

`/tmp/r4hc-slice/r4_600s.csv`: header plus all 239,676 rows with Time < 600, preserving source order. Each candidate `pnl.csv` and `result.json` is byte-identical to `/tmp/r4hc-slice/base/`. Profiles are separate from unprofiled timing.

| Profile | Total recorded s | Strategy callbacks s | Strategy share | Simulator/IO/startup remainder s | R3 self / cumulative s | FV self / cumulative s |
|---|---:|---:|---:|---:|---:|---:|
| base | 64.678 | 55.734 | 86.17% | 8.944 | 26.234 / 36.035 | 7.906 / 9.290 |
| perf_v1 | 31.446 | 24.954 | 79.35% | 6.492 | 12.528 / 14.916 | 1.527 / 2.477 |
| perf_v2 | 44.580 | 36.300 | 81.43% | 8.280 | 15.774 / 23.173 | 2.030 / 3.245 |
| perf_v3 | 35.875 | 27.472 | 76.58% | 8.402 | 10.805 / 14.441 | 1.951 / 3.159 |

Callback times include descendants; remainder includes simulator, CSV and startup. Profiles were taken under changing shared CPU load and are not wall-time speedup estimates. Raw profiles: `/tmp/r4hc-slice/{base,perf_v1,perf_v2,perf_v3}.prof`.

## Unprofiled timing

Five alternating baseline/perf_v1 pairs; all ten successful runs matched both baseline output files byte for byte. Raw seconds in `/tmp/r4hc-slice/bench.json`.
- base: [18.508870497054886, 20.25095292495098, 37.9218370320159, 24.930430973006878, 29.211489629989956]; median 24.930430973006878; range 18.508870497054886–37.9218370320159 s.
- perf_v1: [16.187981601047795, 26.223721132962964, 21.78031399101019, 20.527975953009445, 21.450531526003033]; median 21.450531526003033; range 16.187981601047795–26.223721132962964 s.

Shared CPU load is high (observed load averages 18–25, 14 available CPUs); other full campaign runs are taking 239–260 s against the saved 137.17 s baseline. Overlapping timing ranges make perf_v1 slice speedup inconclusive. Five alternating baseline/perf_v3 pairs completed; see below.


Five alternating baseline/perf_v3 pairs also completed; all ten outputs were byte-identical. Raw timing evidence: `/tmp/r4hc-slice/bench_v3.json`.
- base: [27.542460689030122, 27.183657159970608, 23.70094968401827, 23.315432371979114, 24.163888862996828]; median 24.163888862996828; range 23.315432371979114–27.542460689030122 s.
- perf_v3: [18.21901787898969, 15.841053757991176, 17.185208714043256, 16.108446857950184, 16.020345199038275]; median 16.108446857950184; range 15.841053757991176–18.21901787898969 s.
Slice median ratio: 0.6666330469106618. This is a five-pair slice result, not full-tape acceptance.

Additional perf_v3 shadow replay (`/tmp/r4hc-slice/order_parity.py`, evidence `order_parity.json`): {"public_callbacks": 239676, "private_callbacks": 7518, "sent": 3270, "canceled": 2671, "modified": 0, "ordered_actions_identical": true, "signals_float_hex_identical": true, "result_identical": true}. Each callback ran baseline then candidate on the same feed, checking ordered actions, exact float hex for pred/r3_signal/fv_signal, feature lists, inventory and live order state. This is temporary external evidence, not a retained CI check.

## Full tape: one replay, byte-identical, CPU acceptance unavailable

`hc/hc.py run perf_v1` exited 143 while queued, without creating a run directory. No simulator result or wall time exists for it. `perf_v2` acquired a global flock slot and started before the lead’s LOW-priority update. This is the sole full replay. After that update, queued perf_v3 was interrupted (exit 130); a host process check confirmed no detached perf_v1 survived. No further full replay will be started. The active hc.py process loaded before the CPU-timing update, so its final wall.json may lack cpu_s. Full replay finished successfully. Both pnl.csv and result.json compare byte-identical to hc/runs/r4/baseline (cmp exit 0 for each). PnL 1,096,243.72; d = 0.0 exactly; d_fills = 0; penalty difference = 0.0. Baseline wall 137.17 s; perf_v2 wall 180.36615991592407 s. The old harness receipt contains no cpu_s, and the updated measure reports cpu_ratio = null. The mid-run /proc observation recorded 106.82 CPU s but is only a lower bound, not final CPU time or acceptance evidence. No replacement full replay is authorized.

## Verbatim full-run output

```text
done r4/perf_v2 180s slot 8
FAIL perf_v2                            r4 d=        +0 (+0.00%) t=+0.00 h1=+0 h2=+0 segs+=0/5 top=None dpen=+0 dfills=+0 cpu=Nones xNone None
pnl_cmp_exit=0
result_cmp_exit=0
```

The harness FAIL is its PnL-improvement screen (zero uplift is FAIL); CPU acceptance is independently unverified because cpu_ratio is missing. The sole replay began before the six-slot instruction and acquired slot 8 under the then-active ten-slot harness; no full replay was started after the update.

## Lead handoff

No candidate fully satisfies the requested performance acceptance because the only full replay has no final CPU measurement. Keep the current baseline until the lead decides otherwise. `hc/v/perf_v2.py` is the candidate with verified full-tape byte identity. `hc/v/perf_v3.py` is the preferred implementation for any future acceptance/adoption decision: its slice median was 16.108446857950184 s versus 24.163888862996828 s baseline, with ordered-action and signal parity, but it has no full replay. perf_v1 and perf_v2 are retained as reviewable iterations, not new promoted bases.

Final verification: git diff --check passed; baseline SHA-256 remains unchanged. No commits, pushes or submissions. PERF jobs stopped/completed; no background full replay remains.

## Submission constraint discrepancy

The baseline already imports `ceil`, `floor`, `log1p`, `sqrt`, `tanh` from `math`; candidates preserve that import exactly. This conflicts with the task’s narrower import list, while this worktree README permits standard-library imports. No import substitution was attempted because it could change floating-point results. Lead must reconcile this inherited constraint before submission.
