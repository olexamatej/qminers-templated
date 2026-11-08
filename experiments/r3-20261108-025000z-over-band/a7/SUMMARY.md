# a7 — deep market-order insert beyond the band

Who: agent a7 (research sub-agent), model `claude-sonnet-4-5` / coordinator-set effort, 2026-11-08.
Code: `a7/base_a7.py` = `base.py` + a `DI_*` event trigger. Off by default (`DI_MINQ = 0`) and verified
to reproduce the baseline exactly: **74 175.05 / penalty 264.9 on [0, 900)**.

## Mechanism

`_di()` runs once per callback when `DI_MINQ > 0`. It keeps the max market `order_id` seen per side
(`self.di_hi`, two ints — market ids are monotonic, so `id > hi` means "new order", no set needed) and
fires when a NEW `owner == 'market'` LIMIT order rests `DI_MIN..DI_MAX` ticks behind its own side's
best price with `>= DI_MINQ` lots. It then sets `js_t` / `js_sign` and sends the shared `_JS` IOC, so
`JS_EXTRA`, `JS_SLIP`, `JS_COOL_US`, `OVR_HOLD_US`, `OVR_HOLD_PRED`, `JS_HOLD_US` apply unchanged
(`js_sign = event_sign * DI_DIR`, so `_ovr_ok`'s `s == js_sign * JS_DIR` stays consistent).
Event sign = predicted mid direction: a deep **bid** insert is sign −1 (trade side = −DI_DIR).

## Tape measurement (no-us, train [0, 3600), `a7/di_scan.py`)

Gain = `sign * (mid(t+h) − mid(t))` in ticks/lot, i.e. the price moving TOWARD the insert:

| depth behind own best | size | n/hour | @50 ms | @500 ms | @1 s | @3 s |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1–2 | any | ~295k | +0.04 | +0.19 | +0.21 | +0.26 |
| 3–7 | any | ~85k | +0.15 | +0.95 | +1.30 | +1.6 |
| **8–19** | < 100 | 903 | +0.67 | +4.24 | +7.33 | +11.7 |
| **8–19** | 100–199 | 78 | +0.72 | +4.30 | +6.78 | +10.5 |
| **8–19** | ≥ 500 | 32 | +1.0 | +4.4 | +8.4 | +14 |

Direction confirmed and it is **DI_DIR = +1** (trade toward the insert; a deep bid insert means the
market expects the price to come down to it). The edge exists only at depth 8–19 and only over
**hundreds of milliseconds** — at 50 ms it is ~0.7 ticks/lot, at 1 s ~+4 to +9.

## Runner (5-fold expanding WF; parity 194 339.53, penalty 410)

| name | params | local [0,900) pnl / pen | runner total | Δ vs parity | folds better |
| --- | --- | --- | ---: | ---: | ---: |
| `a7_r1_dirp_q1_hold0` | DI_MINQ 1, DI_DIR +1, DI_QTY 100, OVR_HOLD_US 0 | 68 882 / 4 179 | 168 231 | −13.4 % | 0/5 |
| `a7_r1_dirm_q1_hold0` | DI_DIR −1 (fade) | 61 617 / 1 395 | 150 757 | −22.4 % | 0/5 |
| `a7_r1_dirp_q1_hold50x20` | + OVR_HOLD_US 50 000, JS_EXTRA 20 | 35 690 / 38 915 | 103 889 | −46.5 % | 0/5 |
| `a7_r1_dirp_q100_hold0` | DI_MINQ 100 | 72 315 / 1 003 | 187 214 | −3.7 % | 0/5 |
| `a7_r1_dirp_extra10_hold0` | JS_EXTRA 10 | – | 185 145 | −4.7 % | 0/5 |
| `a7_r1_dirp_q1_noextra` | DI_MINQ 1, DI_QTY 100, **JS_EXTRA 0** | 75 535 / 265 | 195 653 | +0.68 % | 2/5 |
| **`a7_r2_noextra_min100`** | DI_MINQ 100, DI_DIR +1, DI_QTY 200, JS_EXTRA 0, OVR_HOLD_US 0 | 74 483 / 265 | **196 046** | **+0.88 %** | 2/5 |
| `a7_r2_noextra_flip` | DI_MINQ 1, DI_QTY 200, JS_EXTRA 0 | 75 996 / 265 | 196 028 | +0.87 % | 2/5 |
| `a7_r2_noextra_min10` | DI_MIN 10, DI_MINQ 1, DI_QTY 200, JS_EXTRA 0 | 75 097 / 265 | 195 786 | +0.74 % | 4/5 |
| `a7_r2_over_x10_hold10` | JS_EXTRA 10, OVR_HOLD_US 10 000, OVR_HOLD_PRED 0.95 | – | 168 520 | −13.3 % | 0/5 |
| `a7_r2_over_x20_hold20` | JS_EXTRA 20, OVR_HOLD_US 20 000, OVR_HOLD_PRED 0.95 | – | 151 832 | −21.9 % | 0/5 |

Shallow triggers are noise: DI_MIN 5 → 1 427 events/900 s, local pnl −25 k; DI_MIN 3 → 2 587 events,
−76 k (both with JS_EXTRA 0). The signal lives only in the deep band, as the tape table says.

## Best config

```json
{"DI_MINQ": 100, "DI_DIR": 1, "DI_MIN": 8, "DI_MAX": 19, "DI_QTY": 200, "JS_EXTRA": 0, "OVR_HOLD_US": 0}
```
Runner **196 045.53** (folds 27 371 / 34 846 / 67 012 / 26 146 / 40 670, penalty 410), i.e. **+0.88 %**
vs parity, 2/5 folds better. Local continuous train [0, 900) with the same trigger at DI_QTY 100:
**74 483.05**, penalty 264.9 (= baseline). `a7_r2_noextra_min10` is the more consistent sibling
(4/5 folds not worse, +0.74 %).

## Verdict: this over-band scenario cannot pay

Fails the pre-set criterion (+2 % and ≥3/5 folds) — and the over-band version of it fails hard, not
marginally. Reasons, all measured:

1. **Timing mismatch.** The penalty is 10 per ms; break-even is `extra_lots × edge > 10 × ms`. At the
   1 s edge (+7 ticks/lot) 100 extra lots buy only ~70 ms of over-band time — and inside 70 ms the
   tape edge is ~+0.7 ticks/lot, less than half a spread. The signal is worth money on a 0.5–3 s clock
   and the band gives you ~0.07 s. Every hold I tried is a disaster: 20 ms hold → −46 %, 10 ms hold
   with a 0.95 forecast gate → −13 %, plain immediate unwind after a 100-lot over-band IOC → −13 %.
   The tape markouts are also trend carry across a few jump episodes, so the +7 tick figure is an
   upper bound on what any single trade captures, not a per-trade expectation.
2. **Direction is real, band-crossing is not.** `DI_DIR = −1` (fade) is far worse than `+1` everywhere,
   so the tell is genuine. But every cent of profit appears only when the IOC stays INSIDE ±100
   (`JS_EXTRA = 0`, penalty unchanged at 410 = parity): +0.7…+0.9 %. That is a within-band rebalancing
   overlay, not an over-band hold, and it is below the promotion bar (2/5 folds).
3. **Rate.** Deep inserts are 17/hour at any size, 2.5/hour-size ≥ 100 lots. Even the full tape edge
   is a few thousand ticks per hour gross, so there is no volume to rescue a penalty that costs
   10 000/hour of over-band time.

Recommendation: archive as over-band scenario. If the deep-insert tell is kept, it belongs in the
band as a rebalancing trigger (or in the forecast features), which is a different experiment.
