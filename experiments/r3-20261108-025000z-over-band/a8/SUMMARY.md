# a8 — multi-level sweep follow, large size, very short hold

Runner benchmark (5-fold expanding WF on locked train), model `metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4`, effort `medium`, 2026-11-08.
Baseline `r3-20261108-025000z-over-band`: **194 339.53** (penalty 410.5).
Promotion gate: ≥ +2 %. **No config reached the baseline, let alone the gate. Not promoted.**

## What was tested (16 configs, 2 runner rounds, `--inflight 4`)

`JS_SWEEP`/`JS_SWEEP_VOL` trigger, `JS_DIR` ±1, `JS_QTY`/`JS_EXTRA` size, `OVR_HOLD_US = JS_HOLD_US` 5–100 ms, `JS_TP` 1–8, plus `MAX_POS` and `JS_SLIP` probes. Full table in `results.jsonl`.

| config | total_pnl | vs base | penalty |
| --- | --- | --- | --- |
| f_L7v400_h50_tp8 | 192 843.11 | −0.77 % | 1 437 |
| f_L6v300_h10_tp1 | 191 126.79 | −1.65 % | 1 240 |
| f_L6v300_h40_tp8 | 190 817.70 | −1.81 % | 2 579 |
| f_L5v300_h40_tp8 | 179 616.34 | −7.6 % | 8 055 |
| f_L4v200_h15_tp2_small (200/100 lots) | 175 588.15 | −9.7 % | 10 040 |
| f_L4v200_h5_tp1 (fastest possible exit) | 155 686.62 | −19.9 % | 5 529 |
| d_L4v200_h10_tp1 (fade) | 90 669.04 | −53.3 % | 5 587 |
| MAX_POS=400 alone (maker-exit idea) | −1 630 723.78 | dead | 627 642 |

Direction is real and it is **follow**: fading is 3–5× worse than following at the same trigger.
Size does not help — with a flat penalty, `JS_EXTRA` 300 → 800 changed nothing (`JS_QTY` 600 caps the IOC).
Strictness is the only thing that limited the damage: L=8/vol=600 never fires, so it reproduces the baseline exactly.
`MAX_POS > 100` is fatal: the strategy then parks inventory over the band and bleeds ~628 k of penalty.

Local single-window cross-check on full train [0, 3600) (baseline 330 084.76, penalty 889; stopped early
per load instruction) reproduces the same ordering — L7/vol500/h60/tp8 327 470.06 (−0.79 %),
L6/vol300/h40/tp8 325 891.47 (−1.27 %), L5/vol300/h40/tp8 307 697.73 (−6.8 %) — so this is not a fold
artifact (`local_full.jsonl`).

## Why it loses (probe on full train [0, 3600), 71 sweep events, `why_spread.py`)

Sweeps do continue — mid moves with the aggressor **+0.99 tick at 5 ms, +2.39 at 30 ms, +4.56 at 300 ms**.
The problem is where we enter: the trigger fires exactly when liquidity is gone, so the **spread at the event averages 5.75 ticks** (min 5, max 10) and our IOC pays ~2.9 ticks of half-spread.

Taker round trip per lot (entry touch → exit touch, in the sweep direction):

| hold | 5 ms | 30 ms | 100 ms | 200 ms | 300 ms |
| --- | --- | --- | --- | --- | --- |
| gross ticks/lot | −3.70 | −1.74 | −0.82 | **+0.39** | +0.75 |
| penalty at 600 lots | 0.08 | 0.50 | 1.67 | 3.33 | 5.00 |

(Real episodes ran 30–45 ms even with a 10 ms nominal hold — the unwind IOC needs 5 ms to send plus execution — so the penalty column is a floor.)

Gross break-even is ~200 ms, and by then the flat 10/ms penalty costs 8× what the edge earns.
Within the sanctioned 5–50 ms window the trade is 1.7–3.7 ticks/lot underwater before any penalty. The measured runner loss (~−150 … −750 per event) matches exactly.

## Verdict and hand-off

As specified (aggressive IOC in, IOC out, inventory held over the band) this scenario **cannot** pay: the continuation is worth ~2.4 ticks/30 ms while entry costs ~2.9 ticks of half-spread plus a size-independent 10/ms penalty.

The +2.4 → +4.6 tick continuation is still a real signal — harvest it on the **maker** side instead: after a sweep event, rebalance the existing ±100 quotes to be one-sided in the sweep direction (asymmetric `VM_*`/`VG_*`/`QUOTE_OFFSET_*` inside the band). That keeps the drift and never pays the 10/ms. That belongs to the quote-skew scenarios (a1/a2/a7), not to a8; a8 is closed as a negative result.

## Files

`BRIEF.md`, `base_a8.py` (unmodified prepared copy), `r1.json`, `r2.json`, `results.jsonl` (all runner results),
`screen.py`/`screen_full.py` (local screens, stopped early per load instruction), `base_probe.py` + `diag_run.py` (fill/episode recorder), `analyze_probe.py`, `why_spread.py` (mechanism analysis).
