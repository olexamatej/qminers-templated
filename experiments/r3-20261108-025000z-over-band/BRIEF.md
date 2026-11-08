# Over-band scenario sweep — agent brief

Goal: find situations where it PAYS to hold more than 100 lots of inventory (|inv| > 100) for a
short time and eat the penalty. Read `README.md` in this directory (Czech) for the hypothesis.

## Facts you must use

- PnL units = ticks * lots. Penalty is FLAT **10 000 per second = 10 per millisecond** whenever
  |inventory| > 100, independent of how far over. Orders are rejected only if worst-case inventory
  (incl. resting same-side orders) would exceed |1000|.
- Every send/cancel takes 5 ms, so one over-band episode costs at least ~50 (realistically 100+).
  Break-even: `extra_lots * edge_ticks_per_lot > 10 * milliseconds_over_band`.
- The baseline strategy (C003) already sits at |inv| = 100 most of the time (median |inv| = 100),
  so the band is binding: every strong signal hits the cap.
- Smoke tests (15 min window) showed naive long holds (100-500 ms) lose 0.1-1.5 M in penalty.
  Short holds, strong triggers and tight exits are where to look.

## Base and knobs

`base.py` = C003 plus over-band knobs (all off by default = exact C003). Read the class constants
block starting at `# ---- over-band scenarios` and the methods `_over`, `_ovr_ok`, `_js`, `_take`,
`_side`, `_guard`, `_unwind`, `_mom` to understand what each knob does. Existing C003 constants
(e.g. `TAKE_TH`, `TAKE_MAX`, `UNWIND_SLIP`, `VM_*`, `VG_*`) may also be changed.

## Tools (run from repo root `/Users/Matyas.Krejza/Documents/hackathons/qminers-templated`)

1. Quick local screen (native simulator, ~45 s for full train, ~12 s for 900 s). Run ONE at a time:
   ```sh
   uv run python experiments/r3-20261108-025000z-over-band/local_run.py '{"MAX_POS":110,"OVR_HOLD_US":20000}' 0 3600
   ```
   Prints pnl, penalty and counters (`over_episodes`, `over_takes`, `event_iocs`, ...).
   Baseline (all knobs off) on train [0,3600): **pnl 330084.76, penalty 889**.
   On [0,900): pnl 74175.05, penalty 265.
2. Benchmark: the remote runner (5-fold expanding walk-forward on Round 3 train). Do NOT write your own client:
   ```sh
   SWEEP_MODEL=metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 SWEEP_EFFORT=medium \
   python3 experiments/r3-20261108-025000z-over-band/runner_client.py \
     experiments/r3-20261108-025000z-over-band/base.py \
     experiments/r3-20261108-025000z-over-band/aN/r1.json \
     experiments/r3-20261108-025000z-over-band/aN/results.jsonl --inflight 2
   ```
   Config = JSON list of `{"name": "aN_r1_<short>", "params": {"CONST": value}}`; names unique and
   prefixed with your `aN_`. Values are JSON numbers / true / false / null. Jobs take ~1-4 min each
   and queue on HTTP 409 automatically. Run the client in the foreground and wait. Already-done
   names are skipped on rerun. **Runner baseline (parity, all knobs off): total_pnl 194339.53,
   folds [27601.5, 34859.0, 65071.0, 26417.0, 40391.0], total_penalty 410.** A result must beat
   this; target >= +2 % (~198 226) with >= 3/5 folds better.
   Rank: `python3 -c "import json;r=[json.loads(l) for l in open('PATH')];r=[x for x in r if x.get('total_pnl')];[print(x['total_pnl'],x.get('total_penalty'),x['name'],x['params']) for x in sorted(r,key=lambda x:-x['total_pnl'])[:15]]"`
   Keep at most ~8 configs per runner round; the runner is shared with other people.

## Rules

- Work only inside your own directory `experiments/r3-20261108-025000z-over-band/aN/`. Do not edit
  `base.py`, `local_run.py`, `runner_client.py`, other agents' dirs, or anything else in the repo.
  No git commands. Never print or copy `.env`.
- If your scenario needs a code change the knobs cannot express, copy `base.py` to `aN/base_aN.py`,
  edit the copy (keep all defaults reproducing the baseline), and pass `--base aN/base_aN.py` to
  local_run.py / use the copy as the runner base argument. Verify the copy with all new knobs off
  reproduces 74175.05 on [0,900) before using it.
- Procedure: (1) understand the knobs of your scenario; (2) local screens on [0,900) and then full
  [0,3600) to find a non-losing region (start SMALL: holds of 5-50 ms, extras of 20-100 lots, strong
  thresholds); (3) runner round with the 4-8 most promising configs; (4) refine once or twice.
  Stop a direction quickly when penalty dominates.
- Finish by writing `aN/SUMMARY.md`: what you tried (table: params, local pnl/penalty, runner
  total_pnl/folds where run), the best config, delta vs baseline, and your honest verdict on whether
  this over-band scenario can pay and WHY (penalty ms vs edge). Your final message must contain the
  best params JSON, its runner total_pnl and local train pnl, and the verdict.
