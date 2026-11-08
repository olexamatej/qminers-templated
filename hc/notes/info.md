# INFO lane: earlier information about the next mid move (R4)

Attribution: lane lead Dominik Huml / claude-opus-5-5 / xhigh. No workers were spawned. No simulator runs, no harness rows.
Window: 06:59–07:08 UTC, 2026-11-08.

## Method
- Own FIFO replay of `data/round4_public.csv`, single process: `/tmp/info/replay.py` and `/tmp/info/replay2.py`.
  It gives touch-event logs plus book state at the T6 sample times `t` and at `t − {50,100,200,500} ms`.
- Parity: replay mid equals the T6 recorder mid at all 113,476 samples (`mid parity: max |diff| = 0.0  n mismatch 0`).
- Same conventions as T6:
  - pred_total = p_main + r3_signal + fv_signal;
  - y = mid(t+H) − mid(t+5 ms);
  - vol = sqrt(Σ Δmid² over 5 s / 5) > 1.5;
  - fit on 0–3000 s, test on 3000–6000 s, vol samples only (n_fit 18,828, n_oos ≈18,979).
- The gate was pre-registered. incIC = OOS IC(OLS[pt + feats]) − OOS IC(pt). Thresholds: ≥ +0.03 at H = 0.2 s and ≥ +0.02 at H = 0.5 s.

## Gate results (OOS, vol regime). Base IC(pt): 0.4597 at 0.2 s, 0.5129 at 0.5 s
| family | k | incIC 0.2 s | incIC 0.5 s |
|---|---:|---:|---:|
| G1 touch depletion hazard (trades + cancels − joins, relative to touch queue, 50–500 ms; queue fraction vs peak) | 17 | +0.0087 | +0.0028 |
| G2 sweeps / level clears | 8 | −0.0009 | −0.0007 |
| G3 improving inserts / joins at touch, one-sided | 8 | +0.0069 | +0.0084 |
| G4 cancel asymmetry, touch and levels 2–3 | 8 | +0.0012 | −0.0006 |
| G5 event-level signed trade flow 50–500 ms | 4 | +0.0053 | +0.0009 |
| G6 book velocity (Δqi, Δlog touch queue, ladder imbalance 5/10/20 and its change) | 23 | +0.0067 | +0.0102 |
| hazard forms p(empty in 0.2 s), log time-to-depletion (best single) | 1 | +0.0061 | +0.0025 |
| ALL G1–G5 | 49 | +0.0161 | +0.0126 |
| ALL G1–G6 | 72 | +0.0153 | +0.0156 |
| GBM [pt + G1–G5 + hazard] vs IC(pt) | 55 | +0.0087 | −0.0059 |

- Best single features at 0.2 s: nhaz50 +0.0073, nhaz100 +0.0070, fracq +0.0062.
- Best single features at 0.5 s: im500 +0.0060, im200 +0.0041.
- **Verdict: FAIL. No family and no combination passes. Per the pre-registered rule, no code variant was built and no simulation was run.**

## Controls and post-hoc observations (not gate evidence)
- Horizon refit control, OLS [pt + p_main, r3, fv + 25 C006 features] on vol at H: +0.0276 (0.2 s), +0.0319 (0.5 s).
  - Adding all 49 new features on top of it gives only +0.0028 / +0.0033.
  - This matches the known joint-refit result (DESIGN_DRAFT_EVIDENCE: 0.514 → 0.549), which did not translate into PnL.
- Reversed split (fit 3000–6000, test 0–3000): new49 gives +0.0112 (0.2 s) and +0.0126 (0.5 s). Same conclusion.
- Inside C006's hold band (|pt| < 0.5, about 26 % of vol samples), new49 gives +0.055 (0.2 s) under both splits. Base IC there is only 0.05–0.09.
- Offline bang-bang ±100 proxy (aimproxy logic, vol state, OOS) at thresholds 0.5 / 0.75 / 1.0:
  - pt: 387,250 / 408,450 / 406,150;
  - pt + G1 (H 0.2): 386,750 / 417,250 / 418,450;
  - pt + new49 (H 0.2): 371,050 / 396,650 / 405,350.
  - The proxy has no SE and the deltas sit below the ≈20k/h MDE.
- Timing ceiling: knowing the C006 forecast about 100 ms later raises IC at 0.2 s from 0.4597 to 0.5830 (+0.123).
  - The new features explain OOS R² 0.092 of pt(t+100 ms) − pt(t), versus 0.058 from pt alone.
  - So they recover only about +0.016 of a +0.12 timing ceiling.

## Interpretation
- Touch-level precursors (depletion rates, sweeps, insert/cancel asymmetry, event-level flow, book velocity) are already mostly embedded in qi, f100, lbq/laq, r3 and fv.
- The forecast's next move comes from events that have not arrived yet, not from observable book precursors.
- This supports the "information-limited" reading. No INFO variant is recommended for the frozen candidate.

## Files
- `/tmp/info/replay.py`, `/tmp/info/replay2.py`: replays.
- `/tmp/info/gate.py`, `gate2.py`, `gate3.py`, `gate4.py`: gates and controls.
- `/tmp/info/proxy.py`: policy proxy.
- `/tmp/info/lead.py`: timing ceiling.
- Logs `*.log` and data `ev.npz`, `st2.npz`, `feats.npz` are in `/tmp/info/`.
