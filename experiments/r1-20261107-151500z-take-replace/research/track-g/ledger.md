# Track G ledger — policy classes that convert forecast information into PnL

Research track G of push-1m (Claude Opus 5.5 subagent). Train windows only (b, c; Time < 7200 s). Source read-only:
/home/dev/projects/personal/qm-mmpush @ c8be140. Engine: native (`simulator._engine_native`), harness.py competition settings.
Policy file: /tmp/push1m/G/gpol.py = copy of research/hb_oraclepred.py + flag overlays (all off = HB1 exactly).
Runner: /tmp/push1m/G/run.py; raw results: /tmp/push1m/G/results.jsonl (tag = batch|label|MIX|window).
MIX level L: pred = (1-L)·HB1 pred + L·true mid move over MIX_H_US (default 1 s) from the observer tape;
if a config uses a slow signal, slow = (1-L)·causal slow + L·true move over SLOW_H_US. MIX=0 = fully causal.

## G0 parity (15:07)
Hypothesis: gpol with all flags off equals HB1 / E6. Result: c 117 003 / 147 806 / 234 481 and b 113 042 / 140 303 / 225 370
at MIX 0 / 0.2 / 1.0 — exact parity with HB1 and E6 on c. Ceiling on b: MIX=1 gives +99 %, same as c.

## G1 policy classes, window c, MIX 0 / 1.0 (≈15:11)
Hypotheses (before measurement): (1) a flip controller (target ±100 by sign of the 1 s signal, hysteresis 0.5, quote only
toward target) turns a perfect forecast into carry; (2) the same with a deadband that keeps HB1 two-sided quoting;
(3) a continuous per-side inventory limit lim = 100·clip(1 ± LIM_K·slow) (confidence-sized exposure); (4) quote size
scaled by side·pred (SIZE_K 0.5, min 0.5); (5) pull a side when adverse |pred| > 1; (6) step back one more tick when
adverse |pred| > 1. Mechanism: more of the forecast's information goes into inventory/carry, not only quote price.

| policy | MIX 0 c | MIX 1 c | vol MIX 1 |
| --- | ---: | ---: | ---: |
| HB1 | 117 003 | 234 481 | 396 785 |
| flip controller h0.5 | 54 576 (−53 %) | 90 621 | 92 542 |
| flip + neutral deadband h0.5 | 107 168 (−8 %) | 202 913 | 271 645 |
| LIM_K 1 (continuous limit) | 105 684 (−10 %) | 222 963 | 325 792 |
| SIZE_K 0.5 min 0.5 | 115 044 (−2 %) | 230 555 | 381 909 |
| PULL_TH 1 | 117 057 | 234 721 | 364 161 |
| STEP_TH 1 (+1 tick) | 117 057 | 235 044 | 364 703 |

Result: every class that restricts inventory direction loses, even with a PERFECT 1 s forecast. The flip controller earns
0.98/lot but trades 4× less volume. PnL is dominated by flip volume (spread capture); information only pays when it
SELECTS flips without cancelling them. Pull/step-back are neutral (they trigger rarely; strong preds are rare).
Combined with e7 (FAIR_K 1/2 and 3 s horizon worse under perfect info): HB1 at MIX 1 earns 0.59/lot vs oracle ~0.79/lot,
so the per-lot conversion is already ~75 % of the oracle's; the remaining gap is forecast quality and volume.

## G2 take-replace and dual-horizon fair, window c (≈15:15)
Hypotheses: (a) IOC at the touch toward a strong forecast, after cancelling same-side passive quotes so the IOC can use the
whole band ("take-replace", TAKE_OVERSUB), converts large predicted moves into carry without starving flips; (b) adding a
fast (200 ms) signal to fair value (FAIR_KF) separates "about to be picked off" from the 1 s direction.

| policy | MIX 0 c | MIX 0.2 c | MIX 1 c |
| --- | ---: | ---: | ---: |
| HB1 | 117 003 | 147 806 | 234 481 |
| take-replace TH 1.0 (any spread) | 113 325 | **160 439** | 226 647 |
| take-replace TH 1.5 | 117 003 (0 takes) | 149 025 | 236 119 |
| FAIR_KF 0.3 (fast 200 ms) | 114 026 | 148 272 | 232 499 |
| FAIR_KF 0.3 + FAIR_K 0.3 | 117 494 | 142 531 | 219 179 |

Result: dual-horizon fair adds nothing at any MIX. Take-replace helps at MIX 0.2 (+8.5 % vs HB1 at the same information)
but loses at MIX 0: many causal takes happened at spread ≥ 2 where the IOC pays ≥ 1 tick.
Causal pred is calibrated in the tail (obs tapes a/b/c): E[1 s move | pred 1.0–1.25] = 1.09–1.35 ticks, pred 0.75–1.0 →
0.88–0.93 ticks; pred > 1.25 is very rare (≈ 12 events/window). So a spread-1 IOC (cost 0.5 tick) has positive expectation.

## G3/G4 causal take-replace restricted to spread 1 (TAKE_S1), MIX 0 (≈15:19)
Hypothesis: only take when spread == 1 (half-spread cost 0.5 < calibrated expected move).

| TAKE_TH (spread 1, replace) | a | b | c | takes c |
| --- | ---: | ---: | ---: | ---: |
| HB1 | 106 106 | 113 042 | 117 003 | 0 |
| 0.6 | 95 007 (−10.5 %) | 91 901 (−18.7 %) | 96 408 (−17.6 %) | 2 295 |
| 0.7 | 119 855 (+13.0 %) | 113 754 (+0.6 %) | 117 205 (+0.2 %) | 1 513 |
| 0.8 | 127 411 (+20.1 %) | 124 981 (+10.6 %) | 127 555 (+9.0 %) | 902 |
| 0.9 | | 126 843 (+12.2 %) | 129 310 (+10.5 %) | 484 |
| 1.0 | | 121 934 (+7.9 %) | 125 088 (+6.9 %) | 202 |
| 1.1 | | 117 086 (+3.6 %) | 120 202 (+2.7 %) | 63 |
| 1.0 + slip 1 | | 115 193 (+1.9 %) | 115 693 (−1.1 %) | 194 |

Result: **real causal gain**. Spread-1 restriction turns −3 % into +7 % at TH 1.0; optimum TH 0.8–0.9 (+9–12 % on b/c,
+20 % on a at 0.8). Penalty stays small (100–500/window). Slipping through the touch is worse. Earlier campaign takes
(e7, HB1 TAKE_TH) failed because they paid ≥ 1 tick at spread ≥ 2 and were capped by resting quotes.

## G5 take-replace ceiling and refinement (≈15:22)
Note: this batch accidentally ran two harness invocations concurrently (6 worker processes > the 3-process limit, ~2 min);
results are unaffected (deterministic engine) but the rule was breached once; all later batches are sequential.

| policy | MIX | a | b | c |
| --- | --- | ---: | ---: | ---: |
| take-replace s1 TH 0.9 | 0 | 126 562 (+19.3 %) | 126 843 (+12.2 %) | 129 310 (+10.5 %) |
| take-replace s1 TH 0.85 | 0 | 128 052 (+20.7 %) | 125 882 (+11.4 %) | 129 985 (+11.1 %) |
| take-replace s1 TH 0.9, TAKE_MAX 100 | 0 | 126 079 | 126 619 | 128 902 |
| take-replace s1 TH 0.9 | 0.2 | | **178 799** (HB1 140 303, +27 %) | **179 431** (HB1 147 806, +21 %) |
| take-replace s1 TH 0.9 | 1.0 | | 181 783 (HB1 225 370) | 185 095 (HB1 234 481) |

Result: take-replace converts partial information far better than HB1 (MIX 0.2: +21–27 % over HB1 with the same
information). At MIX 1 a fixed 0.9 threshold fires on every ≥ 1-tick true move (1 967 takes, penalty 4.8k) and loses;
the threshold must scale with forecast quality (not tuned at MIX 1). TH 0.85 ≈ 0.9; take size 100 ≈ 200.

## G6/G7 stacking take-replace with tuned HB1 params (≈15:27)
Hypothesis: take-replace (large predicted moves) and E4 fair/edge tuning (small-move quote placement) are complementary.

| policy (MIX 0) | a | b | c | train sum |
| --- | ---: | ---: | ---: | ---: |
| HB1 | 106 106 | 113 042 | 117 003 | 336 151 |
| T0.85 + E4 (FAIR_K .75, S2 .3, INC .2, RED .1) | 130 621 (+23.1 %) | 131 258 (+16.1 %) | 135 783 (+16.1 %) | 397 662 |
| T0.85 + TAKE_LIMIT (marketable limit) | 127 607 | 126 236 | 129 875 | 383 718 |
| T0.85 + cooldown 200 ms | 129 122 | 126 380 | 131 633 | 387 135 |
| **T0.85 + E4 + cooldown 200 ms** | **131 274 (+23.7 %)** | **131 521 (+16.3 %)** | **137 110 (+17.2 %)** | **399 905 (+19.0 %)** |
| T0.80 (+0.1 when not reducing) + E4 + c200 | 131 876 | 133 651 | 134 300 | 399 827 |
| T0.85 + FAIR_K .9/S2 .45/INC .3/RED 0 + c200 | 133 384 | 128 813 | 134 777 | 396 974 |

Result: gains stack (E4 alone was +3.6 %). Plateau ≈ +19 % train; asymmetric threshold and K 0.9 variant are within noise.
Current best real candidate: T0.85 + E4 + c200 (all three windows +16 % or better, penalty ≤ 267/window).

## G8–G10 ceiling of the best policy, standalone parity, latency (≈15:31)
* Best policy (T0.85 + E4 + c200) under information: MIX 0.2 → c 204 404 / b 199 222 (HB1 at MIX 0.2: 147 806 / 140 303,
  so +38 % / +42 % from the same information); MIX 1.0 (fixed TH 0.85) → c 201 800 / b 202 925 (HB1 234 481 / 225 370;
  fixed threshold over-trades lumpy perfect truth, penalty 2–4k).
* best_strategy.py (research code stripped: no numpy, no file reading, MIX removed; params as class constants) reproduces
  gpol exactly: a 131 274 · b 131 521 · c 137 110.
* Latency 10 ms stress: candidate c 133 337 / b 125 845 vs HB1 at 10 ms c 112 798 / b 106 441 (+18 % at equal latency);
  candidate loses 3–4 % from 5→10 ms, same as HB1.

## G11 refinements of the best policy, MIX 0 (≈15:35)
| variant | a | b | c |
| --- | ---: | ---: | ---: |
| best (T0.85 + E4 + c200) | 131 274 | 131 521 | 137 110 |
| + spread-2 takes at |pred| > 1.2 | 131 073 | 130 654 | 136 284 |
| cooldown 500 ms instead of 200 | 130 816 | 132 195 | 137 033 |
| + PULL_TH 0.7 | 124 877 | 124 042 | 130 081 |
Result: none helps. Spread-2 takes pay 1 tick and lose slightly; pulling the adverse side at 0.7 loses ~6k/window (flip
volume again). Cooldown is flat between 200 and 500 ms.

## G12 attribution and remaining table cells (≈15:38)
Hypothesis: part of the best policy's information conversion comes from E4 params (FAIR_K 0.75, smaller edges), part from
takes; a scaled take threshold recovers the perfect-information ceiling.

| policy | MIX 0.2 c | MIX 0.2 b | MIX 1 c | MIX 1 b |
| --- | ---: | ---: | ---: | ---: |
| HB1 | 147 806 | 140 303 | 234 481 | 225 370 |
| E4 only (no takes) | 170 486 | 159 085 | 249 964 | 245 470 |
| best (E4 + takes TH 0.85) | 204 404 | 199 222 | 201 800 | 202 925 |
| best with TH 1.5 | | | **257 099** | **248 316** |
| flip + deadband h0.5 | 151 272 | | | |
| LIM_K 1 | 141 196 | | | |
| SIZE_K 0.5 | 145 916 | | | |

Result: E4 params alone convert information better than HB1 (+13–15 % at MIX 0.2); takes add another +34–40k at
MIX 0.2 (+15k at MIX 0). With a threshold scaled to forecast quality (1.5 at perfect information) the take class reaches
the highest perfect-1 s-forecast ceiling measured in the campaign (257k c / 248k b vs HB1 234k / 225k). Restrictive classes
stay at or below HB1 at MIX 0.2.

## G13 take-threshold sensitivity with E4 + cooldown 200 ms, MIX 0 (≈15:41)
| TAKE_TH | a | b | c | train sum |
| --- | ---: | ---: | ---: | ---: |
| 0.80 | 132 017 | 133 207 | 134 512 | 399 736 |
| 0.85 (candidate) | 131 274 | 131 521 | 137 110 | 399 905 |
| 0.90 | 129 529 | 131 971 | 135 242 | 396 742 |
Result: flat plateau 0.8–0.9 (±0.8 %); below 0.7 the take tail turns negative (G4). 20-min blocks of the candidate:
a 61 834 / 69 440, b 62 051 / 69 470, c 68 803 / 68 307 vs HB1 b 56 371 / 56 671, c 58 440 / 58 563 (wins every block).
best_strategy.py static check: imports math + simulator.models/strategy only, one class, no banned names, 25 416 bytes.

## G14–G17 last refinements and checks (≈15:43–15:50)
| attempt (hypothesis) | a | b | c | result |
| --- | ---: | ---: | ---: | --- |
| best + IMP_TH 0.2 (improve at spread ≥ 2 only with forecast support) | 131 484 | 131 521 | 137 110 | identical; fair already gates improvement |
| best + EDGE2_INC .6 / RED .4 | 130 875 | 130 015 | 133 883 | worse |
| best + EDGE2_INC .5 / RED .3 | 128 609 | 126 735 | 131 125 | worse |
| best, takes only when they flip (TAKE_TH_INC 9) | 130 478 | 131 794 | 137 746 | ≈ same (most takes are flips) |
| best FAIR_K 0.6 | 132 414 | 129 276 | 136 483 | sum 398 173 |
| best FAIR_K 0.9 | 131 642 | 132 057 | 137 314 | sum 401 013 (plateau; keep 0.75 = 399 905) |
| best at 3 ms latency | | 133 476 | 139 751 | monotone in latency (10 ms: 125 845 / 133 337) |

Take threshold vs information (window c): MIX 0.2 → TH 0.6 196 748 · 0.7 **209 327** · 0.85 204 404 · 1.0 188 243;
MIX 1 → TH 0.85 201 800 · 1.2 252 185 · 1.5 257 099. Optimal threshold rises with forecast sharpness
(lumpier, more decisive pred) and must be re-tuned for any new forecast.
Offline (obs tapes, spread 1, |pred| > 0.85): net 1 s gain of a touch IOC after the 0.5-tick cost = 0.51–0.63 tick/lot,
weakly increasing with the opposite touch size (0.47–0.55 for < 100 lots, 0.59–0.71 for > 800) — not worth gating.
Realised take value (~15k/window) is far below the naive 2 000 events × 0.5 × 200 because events cluster (one take
per episode, band saturates) and each take replaces a passive quote that sometimes would have filled at +0.5.

## G18 keep a front-of-queue passive quote instead of taking (≈15:54)
Hypothesis: the take's opportunity cost is the cancelled passive quote; if that quote is at the front of the touch queue
(< K lots ahead), keeping it is better than crossing. Mechanism: TRACK_AHEAD + TAKE_KEEP_AHEAD K (skip the take).
| K | a | b | c | sum |
| --- | ---: | ---: | ---: | ---: |
| 0 (candidate) | 131 274 | 131 521 | 137 110 | 399 905 |
| 1 (we are first) | 127 180 | 130 154 | 137 437 | 394 771 |
| 150 | 121 868 | 125 794 | 131 810 | 379 472 |
Result: rejected. Even a front-of-queue passive quote rarely fills before a strongly predicted move; crossing is better.

