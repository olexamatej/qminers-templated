# a4 — mid-jump event IOC over the band

Agent a4 (research sub-agent). Scenario: `JS_JUMP=N` fires an IOC when one callback moves the mid by
≥ N ticks; `JS_DIR=1` follows the jump, `JS_DIR=-1` fades it. Over-band hold driven only by event
recency (`OVR_HOLD_PRED=null`, `OVR_HOLD_US = JS_HOLD_US`), size `JS_QTY`, cap `BAND+JS_EXTRA`,
price `JS_SLIP` ticks through the touch, `JS_COOL_US=1000`.

Data: Round 3 train only. Local continuous replay (`local_run.py`, native engine) + remote runner
5-fold expanding WF. Baselines: local [0,900) **74 175.05 / penalty 264.9**; runner parity
**194 339.53 / penalty 410**.

## 1. What the jump is actually worth (no trading, offline)

`a4/rec_edge.py` runs `a4/base_a4.py` (copy of `base.py` + a `REC` flag; `REC=0` reproduces
74 175.05 exactly) with `REC=1` over [0,3600) to record the exact `(t, bid, ask)` per callback the
strategy sees (1 439 836 callbacks), then prices every jump like the strategy would pay it:
5 ms reaction latency before the IOC is live, entry IOC at the touch, exit IOC at the opposite touch
− `UNWIND_SLIP`=1, 100 lots, flat penalty 10/ms for `hold + 5 ms`. Full table in `a4/rec_edge.txt`.

| jump ≥ | events /min | hold | raw mid drift, follow (ticks) | executable/lot follow | executable/lot fade | net/episode follow | net/episode fade |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 51.7 | 2 ms | +0.27 | −3.09 | +3.09 | −429 | **+189** |
| 2 | 5.8 | 2 ms | +0.99 | −3.96 | +3.96 | −516 | **+276** |
| 3 | 1.48 | 2 ms | +2.06 | −5.56 | +5.56 | −676 | **+436** |
| 5 | 0.62 | 2 ms | +3.77 | −5.32 | +5.32 | −652 | **+412** |
| 8 | 0.45 | 2 ms | +4.81 | −5.19 | +5.19 | −639 | **+399** |
| 12 | 0.43 | 2 ms | +5.06 | −5.15 | +5.15 | −635 | **+395** |
| 8 | 0.45 | 50 ms | +3.28 | −4.93 | +4.93 | −1093 | −107 |
| 8 | 0.45 | 1000 ms | +2.85 | −5.00 | +5.00 | −10100 | −9600 |

Read: the whole post-jump move is already **inside the touch** 5 ms later — following is negative at
every horizon (you buy the print), fading prices at +3…+5.6 ticks/lot but only at holds ≤ 20 ms, and
the flat penalty (10/ms) eats the entire margin from ~30–50 ms onwards. Break-even at 100 lots needs
≈ +1.1 ticks/lot **net of spread and slip**; the gross fade edge is only +5.5 and spread+`UNWIND_SLIP`
alone costs 2–3.

## 2. Local screens [0,900) (native, one run at a time)

| config (all also `OVR_HOLD_PRED:null`, `JS_COOL_US:1000`, `JS_QTY/JS_EXTRA:100`) | pnl | penalty | eps | event IOCs |
| --- | --- | --- | --- | --- |
| baseline (knobs off) | **74 175.05** | 264.9 | 3 | 0 |
| follow, jump 2 | 43 384 | 8 662 | 34 | 67 |
| follow, jump 3 | 61 401 | 2 306 | 11 | 15 |
| follow, jump 5 | 64 101 | 1 396 | 8 | 9 |
| follow, jump 8 | 64 330 | 1 185 | 7 | 9 |
| fade, jump 2 | 46 656 | 3 632 | 22 | 96 |
| fade, jump 3 | 63 607 | 949 | 6 | 16 |
| fade, jump 5 | 66 261 | 734 | 4 | 10 |
| fade, jump 8 | 66 061 | 734 | 4 | 9 |
| fade j3, hold 2 ms / 8 ms / 0 (`JS_HOLD_US`) | 63 744 / 63 738 / 63 744 | ~830 | 6 | 16 |
| follow j3, hold 2 ms / 8 ms | 62 093 / 61 850 | 1 448 / 1 805 | 12 | 15 |
| follow j3, `JS_QTY=JS_EXTRA=30` | 70 970 | 1 008 | 11 | 13 |
| fade j3, `JS_QTY=JS_EXTRA=30` | **70 241** | 722 | 6 | 16 |
| fade/follow j3, `UNWIND_SLIP=0` | 63 722 / 62 048 | 834 / 1 511 | 6 / 12 | 16 / 15 |

Two mechanism facts came out of this:

1. **`JS_HOLD_US` below ~6 ms is a no-op.** Orders need 5 ms to be accepted, so by the time the IOC
   fills, `now - js_t > JS_HOLD_US` and `_ovr_ok` is already false — hold 0 / 2 ms / 8 ms give
   byte-identical PnL. Real holds (20 ms, `OVR_HOLD_US=20000`) are strictly worse.
2. **The damage is per lot, ~−7 ticks/lot** (−700/episode at 100 lots, −230 at 30 lots), i.e. it
   scales with size, not with the episode. Penalty is only ~1 200 of the ~12 000 loss, so the loss is
   entry spread + `UNWIND_SLIP` + the episode in which C003's own take engine (471 takes / 900 s) is
   locked out by the over-band inventory. `UNWIND_SLIP=0` does not rescue it.

## 3. Runner rounds (5-fold expanding WF, parity 194 339.53 / penalty 410)

| name | params beyond the table above | total_pnl | Δ vs parity | folds |
| --- | --- | --- | --- | --- |
| `a4_r3_s-2_j8_follow_q200` | `JS_JUMP:8, JS_DIR:1, JS_SLIP:-2, JS_QTY:200, JS_EXTRA:200, JS_HOLD_US:10000, OVR_HOLD_US:10000, OVR_HOLD_PRED:null, JS_COOL_US:1000` | **194 724.53** | **+385 (+0.20 %)** | 27602, 34859, 65456, 26417, 40391 |
| `a4_r2_s-2_j8_follow` | same, size 100 | 194 673.53 | +334 | …, 65405, … |
| `a4_r3_s-2_j5_follow`, `a4_r3_s-2_j8_follow_h2` | | 194 673.53 | +334 | identical to above |
| `a4_r2_s-1_j8_follow` | `JS_SLIP:-1` | 194 482.38 | +143 | …, 65214, … |
| `a4_r1_f8_h10_s-1`, `a4_r2_s-2/s-3_j8`, `s-1_j8_q200`, `s-2_j8_h2` | fade, `JS_SLIP ≤ -1` | 194 238.28 | −101 | one fold differs |
| `a4_r1_f8_h10`, `a4_r1_f12_h10` | fade, slip 0, hold 10 ms | 171 931.18 | −22 408 | −11.5 % |
| `a4_r1_f5_h10` / `a4_r1_f3_h10` | fade, slip 0 | 169 435 / 158 493 | −24 904 / −35 847 | |
| `a4_r1_follow8_h10` | follow, slip 0, hold 10 ms | 190 475.86 | −3 864 | |
| `a4_r1_f8_h30` | fade, hold 30 ms | 177 471.48 | −16 868 | |
| `a4_r2_s-1_j5`, `s-1_j8_cool10s`, `a4_r3_s-2_j3_follow` | | 193 623 / 194 066 / 194 027 | −716 / −274 / −313 | |

Everything that really goes over the band loses 2 %–18 %. Every near-parity number has
`total_penalty = 410.47` = parity, i.e. **the mechanism is not active at all there**: with
`JS_SLIP ≤ 0` the IOC limit sits inside the touch and the IOC simply does not fill, so those runs are
the baseline plus a tiny bookkeeping difference. The best row's whole +385 is one fold
(65 071 → 65 456); the other four folds are identical to parity, so it fails the pre-fixed rule
(≥ +2 % and ≥ 3/5 folds better) and is not a mechanism.

## 4. Verdict — archive this scenario

The mid-jump over-band scenario **cannot pay**, for arithmetic reasons, not tuning reasons:

* The penalty is flat in time, so the best possible episode is the shortest one: ~10–12 ms over band
  (IOC accept latency + unwind latency) ≈ 110 penalty per episode. That is the floor, and it is
  already ~25 % of the idealized 100-lot fade edge (+436).
* The jump's post-event drift is worth **+2 to +5 ticks/lot gross**, and ~−5 ticks/lot for a follower
  after the 5 ms reaction delay, because the move is already quoted within a couple of callbacks
  (median spread 1 tick on this tape). A round trip through the touch costs 2–3 ticks/lot
  (spread + `UNWIND_SLIP`), so the net executable edge at the shortest feasible hold is ≈ 0 for the
  fade and clearly negative for the follow — exactly what the runner shows.
* Going bigger (100–200 lots over the band) does not help because the cost is per lot while the
  penalty is per ms: the extra inventory simultaneously blocks C003's forecast takes, which are its
  main PnL source, so the episode costs more than the jump earns. This is why `JS_QTY=30` (70 241) is
  the least-bad local config: it is the least damage, not a profit.
* The fade/follow asymmetry flips between the idealized touch-fill model (+fade) and the simulator
  (+follow at jump 8), which is itself evidence the modeled fade edge is unattainable — it assumes a
  100-lot fill at the touch that the displayed depth (8–214 lots, and stale after a jump) does not
  reliably give.

Where the jump PnL actually lives, per the [peaks handoff](../../research/r3_peaks_20261108/HANDOFF.cs.md),
is **before** the jump (hidden deep insert, +44…+50 ticks/lot on the stale touch) — an order of
magnitude above anything reachable by reacting after the mid already moved. React-after-jump was
already listed as a dead end there; this lane confirms it independently through the over-band
mechanism: with a 10/ms penalty the reaction must start with an edge ≥ 3 ticks/lot net of the
spread, and it has none.

**Best params found** (`a4_r3_s-2_j8_follow_q200`, runner 194 724.53 = +0.20 % vs parity, penalty
410.47 = parity, 4/5 folds identical → not promotable, mechanism effectively inactive):

```json
{"JS_JUMP": 8, "JS_DIR": 1, "JS_QTY": 200, "JS_EXTRA": 200, "JS_SLIP": -2, "JS_COOL_US": 1000,
 "JS_HOLD_US": 10000, "OVR_HOLD_US": 10000, "OVR_HOLD_PRED": null}
```

Files: `a4/base_a4.py` (parity-verified copy + `REC`), `a4/rec_edge.py` / `rec_edge.txt` (offline
post-jump pricing), `a4/sweep.py` + `a4/cfg_r{1..4}.json{,.jsonl}` (local screens), `a4/r{1,2,3}.json`
+ `a4/results.jsonl` (runner), `a4/edge_analysis.py` (raw-CSV book replay — abandoned, the naive L3
replay of `data/round3.csv` produces a crossed book, use `rec_edge.py` instead). `a4/cfg_r4.json`
(`JS_SLIP<0` local screens) were prepared but never run — the negative-slip family was evaluated
on the runner instead after the coordinator flagged laptop load.

