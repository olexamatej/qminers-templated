# a1 — SOFT BAND (MAX_POS > 100 with signal-gated over-band exit)

Agent: a1 sub-agent (research). Parent: C003 / `../base.py` (parity 330 084.76 local, 194 339.53 runner).
Data: Round 3 train only, [0, 900) local screens + runner 5-fold expanding WF. Validation/test untouched.

## Verdict

**NO — the 100 cap is not leaving money on the table via a soft working limit.** Every soft-band
config loses on both axes at once: gross PnL *drops* below baseline **and** the flat penalty grows
by ~1000×. Best config is −391 231 (−201 %) vs the runner baseline, 0/5 folds better. `archive`.

Why (measured, not asserted):

1. **The exit cost is a latency floor and the band is hit ~3×/s.** With instant unwind
   (`OVR_HOLD_US=0`, `MAX_POS=105`) each over-band episode costs 56 penalty units — the 5 ms
   send roundtrip × 10/ms, i.e. the theoretical minimum — and C003 crosses the band **2592 times in
   900 s** (once per ~350 ms). That is ≈160 penalty/s of pure cost against a strategy that earns
   82/s in total. Any real over-band activity costs ~2× the entire strategy's PnL rate.
2. **Break-even edge is unreachable.** 5 extra lots × 56 penalty ⇒ ~11 ticks/lot needed on the
   extra lots per episode. C003's take channel fires at `TAKE_TH = 0.85` ticks and realises ~0.5
   tick/lot on all volume. The needed edge is ~20× the whole signal.
3. **Above 100 there is no spread capture, only directional inventory.** At |inv| ≥ 100 the book can
   only quote the reducing side, so raising `MAX_POS` mostly buys *more resting size in the direction
   that is already being picked off*: gross PnL (pnl + penalty) falls from 74 440 (baseline) to
   64 881 at `MAX_POS=105`, 55 135 at 110, 37 150 at 120 and goes **negative** at 150. The cap is not
   a binding profit constraint, it is an accidental adverse-selection filter.
4. **Forecast gating cannot rescue it.** `OVR_HOLD_PRED` 1.0/2.0 and `UNW_UNDER` 10/30 do not reduce
   episode count (2592 → 2570) because the trigger to go over-band *is* a favourable-forecast fill, so
   the gate admits almost exactly the episodes that cost money; longer/looser holds scale penalty
   near-linearly (56 → 110 → 230 → 738 per episode) with gross never exceeding baseline.
   `UNW_UNDER` additionally destroys gross (re-quoting below the band) and is strictly worse.

## Knob behaviour worth recording (coordinator)

- `OVR_HOLD_PRED = null` does **not** mean "hold regardless of forecast". `_ovr_ok` only *skips* the
  forecast branch when `th is None` and then falls through to `return False`, so with `JS_HOLD_US=0`
  and `OVR_VM=False` a null threshold behaves exactly like `OVR_HOLD_US=0` (immediate unwind) —
  confirmed: both configs produce byte-identical local results (-79 516.8 / 144 397.8). To hold on
  time alone you need `JS_HOLD_US` or `OVR_VM`.
- `MAX_POS` is the **passive quoting cap** (`lb = ls = mp`) as well as the take/guard room, so the a1
  knob set cannot express "takes above the band, quotes at the band". I added `a1/base_a1.py` with one
  extra constant `QUOTE_POS` (0 = C003 default; runner parity job `a1_par_base_a1` = **194 339.53**,
  exact). With `QUOTE_POS=100` the take channel alone could go to 105/110/120 — still hugely negative
  (-196 892 / -235 718 / -311 315), so the conclusion does not depend on the passive channel.
- `UNWIND_SLIP=2` cuts the per-episode penalty slightly (exit fills faster) but throws away edge;
  `UNWIND_SLIP=0` is worse (unfilled unwind ⇒ inventory parked over the band).

## Local screen — native engine, train [0, 900)

Baseline (all knobs off): **pnl 74 175.05**, penalty 264.9, gross 74 440, 3 over-episodes.
`gross` = pnl + penalty (trading result before the breach charge). Local screen only, 1 run each.

| params | pnl | penalty | gross | over_eps | penalty/ep |
| --- | --- | --- | --- | --- | --- |
| `{"MAX_POS":105,"OVR_HOLD_US":0}` | -79 517 | 144 398 | 64 881 | 2592 | 56 |
| `{"MAX_POS":105,"OVR_HOLD_US":5000,"OVR_HOLD_PRED":null}` | -79 517 | 144 398 | 64 881 | 2592 | 56 |
| `{"MAX_POS":110,"OVR_HOLD_US":0,"UNWIND_SLIP":2}` | -86 544 | 141 491 | 54 947 | 2486 | 57 |
| `{"MAX_POS":110,"OVR_HOLD_US":0}` | -89 610 | 144 745 | 55 135 | 2485 | 58 |
| `{"MAX_POS":105,"OVR_HOLD_US":0,"UNWIND_SLIP":0}` | -97 503 | 162 523 | 65 020 | 2588 | 63 |
| `{"MAX_POS":105,"OVR_HOLD_US":5000,"OVR_HOLD_PRED":2.0}` | -97 981 | 162 914 | 64 933 | 2592 | 63 |
| `{"MAX_POS":110,"OVR_HOLD_US":5000,"OVR_HOLD_PRED":2.0}` | -104 492 | 159 684 | 55 192 | 2485 | 64 |
| `{"MAX_POS":120,"OVR_HOLD_US":0}` | -112 639 | 149 789 | 37 150 | 2383 | 63 |
| `{"MAX_POS":105,"OVR_HOLD_US":5000,"OVR_HOLD_PRED":1.0}` | -167 334 | 232 284 | 64 950 | 2591 | 90 |
| `{"MAX_POS":105,"OVR_HOLD_US":5000,"OVR_HOLD_PRED":1.0,"UNW_UNDER":10}` | -184 595 | 222 067 | 37 472 | 2570 | 86 |
| `{"MAX_POS":150,"OVR_HOLD_US":0}` | -185 988 | 164 099 | **-21 889** | 2255 | 73 |
| `{"MAX_POS":105,"OVR_HOLD_US":5000}` | -219 548 | 284 526 | 64 978 | 2588 | 110 |
| `{"MAX_POS":110,"OVR_HOLD_US":5000}` | -215 891 | 271 425 | 55 534 | 2478 | 110 |
| `{"MAX_POS":105,"OVR_HOLD_US":5000,"OVR_HOLD_PRED":1.0,"UNW_UNDER":30}` | -220 797 | 202 331 | -18 466 | 2399 | 84 |
| `{"MAX_POS":120,"OVR_HOLD_US":20000}` | -490 556 | 531 985 | 41 429 | 2360 | 225 |
| `{"MAX_POS":105,"OVR_HOLD_US":20000}` | -524 796 | 590 441 | 65 645 | 2572 | 230 |
| `{"MAX_POS":105,"OVR_HOLD_US":50000}` | -968 920 | 1 036 294 | 67 374 | 2306 | 449 |
| `{"MAX_POS":150,"OVR_HOLD_US":50000}` | -864 779 | 865 148 | 369 | 2050 | 422 |
| `{"MAX_POS":105,"OVR_HOLD_US":100000}` | -1 272 308 | 1 342 113 | 69 805 | 1818 | 738 |
| `{"MAX_POS":150,"OVR_HOLD_US":100000}` | -1 218 589 | 1 240 727 | 22 138 | 1782 | 696 |

(Full 29-row grid kept in `local900.jsonl`; the omitted rows are `MAX_POS` 110/120 at 50 000/100 000 µs
holds and interpolate exactly between the rows shown: every config in the family is between −80 k and
−1.27 M, i.e. never within 150 k of the 74 k baseline.)

## Runner round 1 — 5-fold expanding WF on Round 3 train (`results.jsonl`)

Baseline parity: total_pnl **194 339.53**, penalty 410, folds [27 602, 34 859, 65 071, 26 417, 40 391].

| name | params (base = `../base.py` unless noted) | total_pnl | Δ vs base | penalty | folds |
| --- | --- | --- | --- | --- | --- |
| `a1_par_base_a1` | `{}` (`a1/base_a1.py`) | 194 339.5 | 0 | 410 | [27 602, 34 859, 65 071, 26 417, 40 391] |
| **`a1_q100_t105_h0`** | `{"QUOTE_POS":100,"MAX_POS":105,"OVR_HOLD_US":0}` (`base_a1.py`) | **-196 891.7** | **-391 231 (-201 %)** | 360 923 | [-16 764, -45 788, -51 528, -29 710, -53 100] |
| `a1_q100_t110_h0` | `{"QUOTE_POS":100,"MAX_POS":110,"OVR_HOLD_US":0}` (`base_a1.py`) | -235 718.2 | -430 058 | 367 518 | [-23 741, -53 383, -61 944, -35 003, -61 647] |
| `a1_soft105_h0` | `{"MAX_POS":105,"OVR_HOLD_US":0}` | -276 720.4 | -471 060 | 437 892 | [-37 447, -62 315, -61 829, -48 706, -66 423] |
| `a1_q100_t120_h0` | `{"QUOTE_POS":100,"MAX_POS":120,"OVR_HOLD_US":0}` (`base_a1.py`) | -311 314.6 | -505 654 | 382 720 | [-32 662, -67 556, -84 659, -48 447, -77 990] |
| `a1_soft110_h0_s2` | `{"MAX_POS":110,"OVR_HOLD_US":0,"UNWIND_SLIP":2}` | -313 614.7 | -507 954 | 440 070 | [-44 700, -70 117, -70 433, -53 620, -74 745] |
| `a1_soft105_h5k_p2` | `{"MAX_POS":105,"OVR_HOLD_US":5000,"OVR_HOLD_PRED":2.0}` | -436 065.2 | -630 405 | 596 832 | [-53 417, -88 884, -123 754, -66 540, -103 470] |
| `a1_q100_t110_h5k_p1` | `{"QUOTE_POS":100,"MAX_POS":110,"OVR_HOLD_US":5000,"OVR_HOLD_PRED":1.0}` (`base_a1.py`) | -535 063.3 | -729 403 | 667 003 | [-60 713, -112 107, -155 530, -76 215, -130 499] |

Positive-folds: 0/5 for every config. No refine round was justified — the direction is monotone in
"how much time above the band", and the local and runner pictures agree.

## Best config found

```json
{"QUOTE_POS": 100, "MAX_POS": 105, "OVR_HOLD_US": 0}
```
(base `experiments/r3-20261108-025000z-over-band/a1/base_a1.py`) — runner total_pnl **-196 891.7**
(local equivalent `{"MAX_POS":105,"OVR_HOLD_US":0}`: train [0,900) pnl **-79 517**, penalty 144 398).
It is "best" only in the sense of least harmful; it is not a candidate. With the stock knob set only
(`base.py`), the best is `{"MAX_POS":105,"OVR_HOLD_US":0}` → runner -276 720.4.

## What this tells the wider sweep

- Success criterion (≥ +2 %, ≥ 3/5 folds) is unreachable for any policy whose over-band trigger is a
  normal quoting/forecast fill: the trigger fires ~3×/s, so the flat 10/ms charge is charged at a
  rate comparable to the whole strategy's income. Over-band can only pay when the extra lots earn
  ≥ ~11 ticks/lot within one 5 ms roundtrip, i.e. a one-shot jump/burst, not a soft cap. Scenarios
  with a rare, large, immediate trigger (JS jump-follow with `JS_EXTRA`, `OVR_TAKE_EXTRA` on an extreme
  forecast) at least have the right *shape*, and even they need the trigger to be rare (episodes/s,
  not episodes/callback).
- Do not spend time on `UNW_UNDER` or hold-length tuning: hold length only scales penalty linearly, and
  `UNW_UNDER` trades real edge for penalty.
