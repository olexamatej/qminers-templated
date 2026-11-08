# a5 — aggressive volume bursts (JS_VOL) over the band

Model / effort: `claude-opus-5-5` / high. Data: Round 3 train only, local [0,900) + [0,3600) screens,
runner 5-fold expanding WF. Parity baseline: runner **194 339.53** (folds 27601.5 / 34859.0 / 65071.0 /
26417.0 / 40391.0, penalty 410), local [0,900) **74 175.05** (penalty 264.9).

## 1. Signal study first (`burst_study.py`, no orders sent, 1.44 M callbacks, [0,3600))

Burst = one callback with taker-owner volume ≥ V on one book side, strictly more than the other side
(exactly the `_js` definition). Table = mean *signed* forward mid move in ticks (continuation positive),
events de-overlapped to ≥ 2 s apart.

| V | n (buy/sell) | 5 ms | 20 ms | 50 ms | 200 ms | 500 ms | 1000 ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 300 | 854 / 870 | +0.11 | +0.27 | +0.37 | +0.72 | +1.23 | +1.55 |
| 800 | 295 / 303 | +0.21 | +0.45 | +0.64 | +1.17 | +1.85 | +2.20 |
| 1200 | 118 / 132 | +0.27 | +0.53 | +0.77 | +1.33 | +2.18 | +2.61 |
| 2000 | 22 / 36 | +0.25 | +0.55 | +0.84 | +1.45 | +2.30 | +2.68 |
| 3000 | 8 / 11 | +0.21 | +0.50 | +0.44 | +1.44 | +2.06 | +2.00 |

Two facts decide the scenario:

1. Bursts **continue** (fade is wrong — `JS_DIR=-1`, V=800 lost 21 k penalty / 15 min, local pnl 17 k).
2. The edge is *tiny and slow*: it saturates near 2–3 ticks total and needs hundreds of ms to appear.
   Break-even for `L` extra lots held `m` ms is `edge ≥ 10·m/L` ticks, i.e. for L=100: 0.5 t @5 ms,
   2 t @20 ms, 5 t @50 ms, 20 t @200 ms. Measured edge is 2–8× below that at every horizon, and the
   5 ms order latency plus one unwind IOC puts the realistic floor at ~10–15 ms (100–150 penalty/episode).

## 2. Local screens [0,900) (baseline 74 175.05 / pen 264.9)

| Config (JS_DIR=1 unless noted, OVR_HOLD_PRED=null, JS_HOLD_US=OVR_HOLD_US) | pnl | pen | event IOCs | over-episodes |
| --- | --- | --- | --- | --- |
| V=800, hold 20 ms | 53 546 | 11 570 | 166 | 52 |
| V=800, no hold | 58 538 | 4 348 | 166 | 52 |
| V=300, hold 20 ms | 40 557 | 20 093 | 309 | 89 |
| V=800, fade, hold 20 ms | 17 116 | 21 348 | 166 | 120 |
| V=1200, hold 5 / 20 / 60 ms | 69 464 / 66 990 / 60 138 | 1 789 / 4 944 / 13 412 | 75 | 24 |
| V=2000, hold 5 ms | 75 819 | 625 | 22 | 7 |
| V=2000, hold 5 ms, JS_SLIP=1 | 76 181 | 625 | 22 | 7 |
| V=2000, hold 5 ms, SLIP=1, UNWIND_SLIP=0 | 76 181 | 625 | 22 | 7 |
| V=2000, hold 5 ms, SLIP=1, USLIP=0, QTY=150 | 76 933 | 625 | 22 | 7 |
| V=2000, hold 5 ms, SLIP=1, USLIP=0, QTY=200 | 77 099 | 725 | 22 | 9 |
| **V=2000, hold 5 ms, SLIP=1, USLIP=0, EXTRA=100, QTY=150, cool 5 s** | **77 133** | 525 | 20 | 6 |
| V=3000, EXTRA=200, QTY=300, hold 5 ms | 73 459 | 827 | 9 | 11 |
| **V=2000, SLIP=1, USLIP=0, EXTRA=0 (no over-band)** | 77 022 | 264.9 | 19 | 3 |

Hold length was flat-to-harmful everywhere (`OVR_HOLD_US` = 2 / 5 / 10 / 20 / 60 ms never beat 0; at
V=1200 the 60 ms hold cost +11.6 k penalty for +0 k gain). Long holds (50 ms+) are strictly dominated.
Local noise between adjacent variants is ±0.5 k, so local ordering above 77 k is not resolvable —
the runner decided.

## 3. Runner round (`a5/r1.json` → `a5/results.jsonl`)

`a5_ctrl_uslip0` = 194 399.6 (+60): `UNWIND_SLIP=0` alone is neutral, so the numbers below are not
an artefact of the cheaper unwind used by the family.

| Name | total_pnl | Δ vs parity | pen | folds better |
| --- | --- | --- | --- | --- |
| a5_inband_c5 (EXTRA=0, burst **within** band) | **195 027.62** | **+688 (+0.35 %)** | 450 | 3/5 |
| a5_ctrl_uslip0 | 194 399.62 | +60 | 350 | 1/5 |
| a5_x40q100_c5h5 | 192 922.85 | −1 417 | 1 325 | 3/5 |
| a5_x100q150_c5h5 | 190 325.92 | −4 014 | 1 586 | 2/5 |
| a5_x100q150_c5h0 (no hold) | 190 325.92 | −4 014 | 1 586 | 2/5 |
| a5_x100q200_c5h5 | 190 117.92 | −4 222 | 1 586 | 2/5 |
| a5_x100q150_c2h5 (cool 2 s) | 189 491.51 | −4 848 | 1 740 | 2/5 |
| a5_x150q250_c5h5 | 184 968.13 | −9 371 | 2 834 | 0/5 |

Dose–response is monotone: over-band extra 0 → 40 → 100 → 150 lots gives +688 → −1 417 → −4 014 →
−9 371. `OVR_HOLD_US` 0 vs 5 ms changes nothing (identical PnL), i.e. the burst-gated hold path is not
what loses — the *extra lots themselves* do, because they must be unwound through the touch and they
steal band room from C003's own quotes while the 10/ms clock runs.

## 4. Best config

Runner-best (and the only one above parity), **with the over-band part switched off**:

```json
{"JS_VOL": 2000, "JS_DIR": 1, "OVR_HOLD_PRED": null, "JS_COOL_US": 5000000, "OVR_HOLD_US": 0, "JS_SLIP": 1, "UNWIND_SLIP": 0, "JS_EXTRA": 0}
```

runner total_pnl **195 027.62** (+0.35 % vs parity 194 339.53, 3/5 folds better, penalty 450);
local train [0,900) **77 022.1** (penalty 264.9) vs baseline 74 175.05.
Best *over-band* variant: `{"JS_VOL":2000,"JS_DIR":1,"OVR_HOLD_PRED":null,"JS_COOL_US":5000000,
"OVR_HOLD_US":5000,"JS_HOLD_US":5000,"JS_SLIP":1,"UNWIND_SLIP":0,"JS_EXTRA":100,"JS_QTY":150}` →
190 325.92 (−2.1 %).

## 5. Verdict

**This scenario cannot pay. Archive.** Volume bursts are the only one of the tested events with a real
directional edge (continuation, +0.35 % when traded inside the band at V≈2000, 19–22 events/hour), but
that edge is far too small and too slow to buy inventory above ±100: 100 extra lots must earn
`ms/10` ticks, while the whole burst is worth ≈0.25 tick in 5 ms, 0.55 tick in 20 ms and never more than
≈2.7 ticks even after a second. Total burst edge on 100 lots ≈ 270 tick·lots; a 500 ms hold costs 5 000
penalty and even the minimal 10–15 ms episode costs 100–150 plus one tick of unwind slip per lot. The
measured penalty/edge gap is a factor of 2 at the theoretical floor and grows to 10–20× at any hold a
5 ms-latency book can actually execute, and the runner shows a clean monotone loss in `JS_EXTRA`.
Do not revisit volume bursts as an over-band trigger; if the burst signal is kept at all, keep
`JS_EXTRA=0` (a small in-band win, well below the pre-registered +2 % bar on its own).
