# EXEC lane (R4 hill-climb) — running log

Lane lead: member Dominik Huml · model `claude-opus-5-5` · reasoning effort xhigh (as assigned in the lane brief).
Workers: none spawned. The mechanism is a 20-line flag, and briefing a worker would have cost more time than it saved.

Base: `strategies/baseline.py` sha256 9a02addf… → `hc/v/exec_base.py` (+ CHASE flags, default 0 = baseline).
Offline inputs: `logs/autopsy/core/{fills,orders}.csv.gz` and `trace-recovered.npz` (core run = baseline with RIDE=False).
Scripts: `/tmp/exec_lane/a1.py` … `a7.py`. They are single-process, read-only and outside the repo.

## 07:00–07:06 offline gate (observations)

- Take fills: calm 216,927 lots, vol 232,236 lots, each −0.5 tick/lot at fill (`capture`). Markout per lot, net of spread, at
  0.1/0.5/1/5 s: calm −0.29/+0.34/+0.55/+0.77, vol +0.05/+1.17/+1.74/+3.02.
- **Idea 3 (hysteresis).** Vol take pairs that reverse within 0.5 s: 405 pairs, 47k lots, round trip −65k. But
  the reversal takes themselves are as informed as the average vol take: their 0.5 s markout is +1.06 / +1.44 / +0.96
  in the 0.1–0.2 / 0.2–0.3 / 0.3–0.5 s bins, against +1.17 for all vol takes. Only the 0–0.1 s bin is weak (+0.21, 4.2k lots),
  worth at most ~4k. Expected gain < 1 %, so not implemented. Calm reversals within 0.5 s are only 54 orders.
- **Idea 4 (cross-leg).** Maker fills opposite to a take sent ≤ 0.5 s earlier: 158 fills, 14k lots, 1 s markout
  ≈ +0.1/lot (neutral). Removing them all is worth ≈ +1k. Not implemented.
- **Idea 2 (size/price).** VT_SLIP 1/2 and TAKE_S1=False were already killed (quick screen). TAKE_MAX/VT_MAX=100 are in the lead's wave A.
  TAKE_LIMIT is a near no-op in vol: the rested remainder is a kind-0 quote, and `_side` cancels it on the next callback because buy=sell=0 while gated.
- **Idea 1 (passive-first).** Vol take edge decays fast: the mid moves +0.56 tick within 0.1 s of a vol take fill and +1.68 within 0.5 s.
  A passive order fills only on adverse flow. No offline support for ≥ 1 %, so not implemented.
- **Carry gap.** In vol, actual carry is 889,490 against 979,800 for "±100 at the last take's sign". Measured against the last take
  *fill* sign the gap is 59,110, of which 44,540 accrues while inventory is still on the old side after a partially filled flip.
  The 10–50 ms after a take fill alone hold 26,510 of it.
- **Residual after partial take (vol, residual ≥ 20 lots).** Misaligned and spread 1 just after the fill: 141 takes, 19,852 residual lots.
  The mid moves in the take direction +0.52 / +1.78 / +1.96 / +2.76 tick at 20 / 50 / 100 / 500 ms.
  The follow-up same-sign take comes after a median 154 ms (70 % of cases). At spread 2 the move is weak (+0.26 at 100 ms, +0.74 at 500 ms),
  so there is no chase at spread ≥ 2. In calm, misaligned spread-1 residual is 11.5k lots: +0.66 at 100 ms, +1.37 at 1 s.
  Offline gross ≈ 20k lots × ~1.6 + 10k × ~0.6 (vol) + ~8k (calm) ≈ 40k, before reversal costs. **Passes the ≥ 1 % gate.**

## Mechanism built: CHASE (residual completion of a partially filled take)

After a take IOC leaves inventory short of ±MAX_POS in its direction, send a same-sign IOC at the spread-1 touch on the next callback.
The chase ignores the take cooldown, TSL and the take threshold. It requires sign·t_pred > CHASE_TH, an original take at most CHASE_WIN_US old,
a residual ≥ CHASE_MIN and touch lots ≥ CHASE_OPPQ. A chase does not reset the cooldown or the window anchor.
CHASE=1 covers vol only and CHASE=2 covers vol and calm.

## Runs

### Wave 1 (07:07–07:13 UTC), `hc/specs/exec_w1.txt`, base `hc/v/exec_base.py`
```
FAIL exec_ca                            r4 d=   -10,916 (-1.00%) t=-4.62 h1=-3,370 h2=-7,546 segs+=0/5 top=None dpen=+0 dfills=+305 cpu=219s x1.6 {'CHASE': '2'}
FAIL exec_cv                            r4 d=      -515 (-0.05%) t=-0.31 h1=+81 h2=-596 segs+=2/5 top=None dpen=+0 dfills=+131 cpu=207s x1.51 {'CHASE': '1'}
FAIL exec_off                           r4 d=        +0 (+0.00%) t=+0.00 h1=+0 h2=+0 segs+=0/5 top=None dpen=+0 dfills=+0 cpu=208s x1.52 {}
LEAN exec_cv_th5                        r4 d=    +2,308 (+0.21%) t=+2.36 h1=+1,072 h2=+1,236 segs+=5/5 top=0.293 dpen=+0 dfills=+79 cpu=210s x1.53 {'CHASE': '1', 'CHASE_TH': '0.5'}
```
- Control parity: `exec_off` pnl.csv is byte-identical to `hc/runs/r4/baseline/pnl.csv`, and result.json pnl, fills and penalty are identical.
- CPU: `exec_off` 208 s and `exec_cv_th5` 210 s on the same loaded machine, a ratio of 1.01 against the control.
  The x1.5 against the 137.1 s baseline is machine load: the control shows it too.
- Segments: exec_cv_th5 [447, 608, 126, 291, 836]; exec_cv [-43, 42, -1214, -70, 770]; exec_ca [-1530, -1411, -3208, -2663, -2104].
- Interpretation: the offline estimate (+22k for the vol chase) was ~10× too optimistic. Chasing on a weak forecast (TH 0)
  is noise, and the calm chase loses. Calm chases bypass TSL right after the take moved the mid, which is exactly what TSL protects against.
  Only chasing while the vol take threshold still holds is mildly positive.

### Wave 2 (pre-registered 07:14): robustness of exec_cv_th5 + R3 guard
- `exec_cv_th5` R3 guard. Round-B rule: R3 Δ ≥ −0.5 %.
- `exec_cv_th5_w100` (window 100 ms) and `exec_cv_th5_oq30` (CHASE_OPPQ 30, the same depth filter as takes).
  Reading: if both stay > 0, the LEAN is not a tuned artifact. If oq30 ≈ th5, the gain comes from the cooldown bypass; if oq30 ≈ 0, it comes from the OPPQ bypass.
  No further widening.
- **07:14 amendment, before any wave-2 run started:** the lead's wave A `vt_cool20` measured
  `LEAN vt_cool20 r4 d=+2,197 (+0.20%) t=+2.46 h1=+986 h2=+1,211 segs+=5/5 top=0.288 dfills=+18`.
  Its per-block Δ correlates with exec_cv_th5 at 0.942 (60 s blocks) and 0.937 (10 s blocks), and the 25 shared 10 s blocks hold
  +2,410 of th5 and +2,174 of cool20. Both are the same effect: a faster same-sign follow-up take in vol.
  This also answers the oq30 question: vt_cool20 keeps OPPQ 30, so the gain is the cooldown bypass.
  w100/oq30 were cancelled unrun to free slots. They were replaced by one decision-relevant run:
  `exec_cv_th5_c20` = CHASE=1 CHASE_TH=0.5 VT_COOL_US=20_000 (additivity test). The R3 guard of exec_cv_th5 continues.

### Wave 2 results (07:15–07:22 UTC)
```
LEAN exec_cv_th5                        r3 d=    +3,758 (+0.63%) t=+2.49 h1=+1,350 h2=+2,408 segs+=5/5 top=0.164 dpen=+0 dfills=+74 cpu=234s xNone {'CHASE': '1', 'CHASE_TH': '0.5'}
LEAN exec_cv_th5_c20                    r4 d=    +2,331 (+0.21%) t=+2.36 h1=+1,032 h2=+1,299 segs+=5/5 top=0.29 dpen=+0 dfills=+85 cpu=190s x1.39 {'CHASE': '1', 'CHASE_TH': '0.5', 'VT_COOL_US': '20_000'}
```
- R3 guard of exec_cv_th5 is +0.63 %, above the round-B floor of −0.5 %. The R3 ref is `hc/runs/r3/baseline`. xNone means the R3 ref has no cpu_s.
- Combining with VT_COOL_US=20_000 does not add: +2,331 against +2,308 (th5) and +2,197 (cool20). Same effect, confirmed.
- 07:19: started the R3 guard of `exec_vtc20` on the exec slot pool. It is a byte-identical copy of the lead's `vt_cool20.py` under an exec name, so it cannot collide with the lead's run dirs.
```
PASS exec_vtc20                         r3 d=    +3,861 (+0.65%) t=+2.81 h1=+1,379 h2=+2,482 segs+=5/5 top=0.183 dpen=+0 dfills=-1 cpu=240s xNone {'VT_COOL_US': '20_000'}
```

## Conclusion (07:25 UTC)
- R4 runs used: 5 of 10 (exec_off, exec_cv, exec_ca, exec_cv_th5, exec_cv_th5_c20), plus 2 R3 guards (exec_cv_th5, exec_vtc20).
- The only execution gain found is a faster same-sign follow-up take in vol, worth about +2.2–2.3k on R4 (+0.2 %, t ≈ 2.4) and +3.8k on R3.
  `VT_COOL_US=20_000` (param only) and `CHASE=1 CHASE_TH=0.5` (code) deliver it equally; they do not add.
- Recommendation: if anything, take `VT_COOL_US=20_000`. It needs no new code, has a higher t on R4 and R3, adds 18 fills against 79, and has a PASS-grade R3 row.
  Do not combine it with CHASE. Do not use CHASE=2 or CHASE_TH=0.
- Hysteresis, passive-first and cross-leg fixes failed the offline gate (< 1 % expected). vt_cool150 (−7.5k, t −2.45) corroborates the hysteresis rejection.
