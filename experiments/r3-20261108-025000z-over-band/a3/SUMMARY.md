# a3 — passive capacity beyond the band (absorbing sweeps)

Agent a3 (`anthropic/claude-opus-5-5`, high). Scenario: let resting quotes and the fill guard
tolerate exposure above the band (`CAP_EXTRA` / `GUARD_EXTRA`) so a large aggressive sweep that
takes our quotes leaves us with extra lots at a good price; exit the excess with the over-band IOC
(`OVR_HOLD_US` / `OVR_HOLD_PRED` / `UNW_UNDER` / `UNWIND_SLIP`). Also tried deeper/bigger ladders
(`MAX_DEPTH`, `ORDER_SIZE`, `MAX_ORDERS`) and C003 edge constants (`EDGE_INC`, `EDGE2_INC`).

Method: 40 local screens on train [0, 900) (native engine, `a3/screen.py`, results in
`a3/local900.jsonl`), then one runner round of 7 configs, 5-fold expanding WF
(`a3/r1.json` → `a3/results.jsonl`). Baselines: local [0,900) pnl 74 175.05 / penalty 265;
runner total_pnl 194 339.53 / penalty 410. No local full-window runs (coordinator stopped local
simulations after round c4). No code copy was needed — every idea tested is expressible with knobs.

## Runner round 1 (5-fold expanding WF; baseline 194 339.53)

| name | params | total_pnl | Δ% | penalty | folds better |
| --- | --- | --- | --- | --- | --- |
| a3_r1_edgectrl | `EDGE_INC:2.0, EDGE2_INC:2.5` (no over-band at all, control) | 189 354.53 | −2.6 % | 360 | 2/5 |
| **a3_r1_cap20_u10** | `CAP_EXTRA:20, GUARD_EXTRA:20, EDGE_INC:2.0, EDGE2_INC:2.5, UNW_UNDER:10` | **170 582.64** | **−12.2 %** | 17 255 | 1/5 |
| a3_r1_cap20_u0_hold5 | `CAP_EXTRA:20, GUARD_EXTRA:20, EDGE_INC:2.0, EDGE2_INC:2.5, UNW_UNDER:0, OVR_HOLD_US:5000, OVR_HOLD_PRED:0.6` | 170 192.71 | −12.4 % | 17 329 | 1/5 |
| a3_r1_cap60_u0 | `CAP_EXTRA:60, GUARD_EXTRA:60, EDGE_INC:2.0, EDGE2_INC:2.5, UNW_UNDER:0` | 165 616.00 | −14.8 % | 18 958 | 1/5 |
| a3_r1_cap60_u50_e2i4 | `CAP_EXTRA:60, GUARD_EXTRA:60, EDGE_INC:2.0, EDGE2_INC:4.0, UNW_UNDER:50` | 157 749.17 | −18.8 % | 19 153 | 1/5 |
| a3_r1_cap10 | `CAP_EXTRA:10, GUARD_EXTRA:10` (naive) | 112 225.33 | −42.3 % | 78 492 | 0/5 |
| a3_r1_cap60 | `CAP_EXTRA:60, GUARD_EXTRA:60` (naive) | 78 049.07 | −59.8 % | 94 821 | 0/5 |

## Local screens, [0, 900) (baseline 74 175 / penalty 265; gross = pnl + penalty)

| name | params | pnl | penalty | gross Δ vs base | over_episodes |
| --- | --- | --- | --- | --- | --- |
| ctrl_ei2_e2i25 | `EDGE_INC:2.0, EDGE2_INC:2.5` (no over-band) | 75 925 | 215 | +1 485 | 2 |
| cap20_u10 | `CAP_EXTRA:20, GUARD_EXTRA:20, EDGE_INC:2.0, EDGE2_INC:2.5, UNW_UNDER:10` | 61 353 | 11 843 | −1 244 | 218 |
| ei2e2i25_u0 | `CAP_EXTRA:60, GUARD_EXTRA:60, EDGE_INC:2.0, EDGE2_INC:2.5` | 58 743 | 13 199 | −2 498 | 212 |
| e2i4 | `CAP_EXTRA:60, GUARD_EXTRA:60, EDGE_INC:2.0, EDGE2_INC:4.0, UNW_UNDER:50` | 56 754 | 12 032 | −5 654 | 225 |
| ei2e2i25_hold5p6 | …+ `OVR_HOLD_US:5000, OVR_HOLD_PRED:0.6` | 55 429 | 14 559 | −4 452 | 218 |
| ei3e2i6_cap60_u10 | …+ `EDGE_INC:3.0, EDGE2_INC:6.0, MAX_DEPTH:6` | 54 700 | 15 132 | −4 608 | 217 |
| einc2_cap200 | `CAP_EXTRA:200, GUARD_EXTRA:200, EDGE_INC:2.0, UNW_UNDER:50` | 32 766 | 23 746 | −17 929 | 238 |
| cap10 | `CAP_EXTRA:10, GUARD_EXTRA:10` (naive) | 29 575 | 42 999 | −566 | 800 |
| cap40 | `CAP_EXTRA:40, GUARD_EXTRA:40` (naive) | 15 803 | 53 561 | −5 076 | 892 |
| cap60 | `CAP_EXTRA:60, GUARD_EXTRA:60` (naive) | 476 | 56 477 | −17 487 | 922 |
| cap100 / cap200 | naive | −11 155 / −38 318 | 62 839 / 75 827 | −22 756 / −36 931 | 979 / 1069 |
| cap40_h20p6 | `CAP_EXTRA:40, GUARD_EXTRA:40, OVR_HOLD_US:20000, OVR_HOLD_PRED:0.6` | −3 357 | 59 891 | −17 906 | 811 |
| cap60_g0 / cap60_g30 | `CAP_EXTRA:60` with `GUARD_EXTRA` < `CAP_EXTRA` | −5.49 M / −6.59 M | 5.55 M / 6.65 M | catastrophic | 675 / 690 |

Knob-by-knob observations (local, [0,900)):

- `GUARD_EXTRA` must equal `CAP_EXTRA`. Smaller guard margin (0 or 30 with `CAP_EXTRA:60`) is
  catastrophic: the guard cancels the over-band quotes, the replace loop re-sends them, and the book
  sits over the band for effectively the whole session (5–6 M penalty).
- `UNWIND_SLIP` 2 and 3 are byte-identical to 1 (marketable limit fills at the touch); `UNWIND_SLIP:0`
  is worse (68 k penalty) because the unwind IOC stops filling and the excess is held longer.
- Holds never help: `OVR_HOLD_US` 5 000 with forecast support ≥0.6 cut penalty only slightly
  (56 k → 51 k at cap40) and 20 000 ms made it worse. Forecast-supported holding is exactly the
  "pay 10/ms for a 1 s signal" trap.
- `MAX_DEPTH` 4/6 changes nothing on its own (fair-based targets already sit inside depth 2 and the
  depth cap only truncates); `ORDER_SIZE` 100/50 and `MAX_ORDERS` 2 are neutral-to-worse — the ladder
  geometry never binds, capacity is what binds.
- `UNW_UNDER` (exit margin) is a real penalty lever (56 k → 46 k at 50) but the margin is dumped from
  *core* inventory at a marketable IOC, so gross deteriorates; ~10 lots is the best compromise.
- Deep quoting on the inventory-increasing side (`EDGE_INC`, `EDGE2_INC`) is the only lever that
  meaningfully reduces the damage (922 → 225 episodes, 56 k → 12 k penalty) — mostly because the
  extra capacity then barely quotes at all. Its cost converges to the no-capacity control, which is
  itself −2.6 % on the runner.

## Best config found

```json
{"CAP_EXTRA": 20, "GUARD_EXTRA": 20, "EDGE_INC": 2.0, "EDGE2_INC": 2.5, "UNW_UNDER": 10}
```

runner total_pnl **170 582.64** (folds 15 994 / 32 038 / 66 885 / 19 331 / 36 335, penalty 17 255),
local train [0,900) pnl **61 353** (penalty 11 843, 218 over-band episodes).
Δ vs baselines: runner −12.2 %, local −17 %. Criterion not met on any axis.

## Verdict: this scenario does not pay, and the arithmetic says why

1. **The extra passive fills are already gross-negative before any band cost.** Gross (pnl + penalty)
   is below the baseline gross for *every* `CAP_EXTRA` value tested: −0.6 k at 10 lots, −3.8 k at 20,
   −5.1 k at 40, −17.5 k at 60 (900 s). At cap60 that is ≈ −19 per episode over ~220–920 episodes with
   tens of extra lots each, i.e. roughly **−0.5 … −0.9 tick per extra lot of realized adverse
   selection**. Sweeps in this tape continue *through* the ladder instead of reverting inside the few
   milliseconds we can afford to stay over the band. Deeper quotes do not fix the sign, they only
   remove the fills.
2. **Break-even is unreachable with resting orders.** With a flat 10/ms penalty and 5 ms send latency,
   one episode costs ≥60 (measured: ~6.1 ms/episode at the exit floor, 61 penalty units). To break
   even on 60 extra lots you need ≥1 tick of *realized* edge per lot inside those 6 ms; the quote sits
   only `EDGE`=0.15 (spread 1) / `EDGE2`=0.75 (spread ≥2) from fair, and the observed continuation is
   multiple ticks against us. Larger `CAP_EXTRA` does not rescue it, because the marginal extra lot
   has negative edge, not zero edge — the flat penalty only amortises *latency*, not adverse selection.
3. **This strategy is pinned at |inv| = 100, so over-band capacity is picked off ~1×/s, not
   event-style.** Naive cap60 produced 922 episodes in 900 s — being over the band becomes a
   near-continuous state (56 k penalty) rather than a rare, well-priced event. The band-bound
   inventory loop also gets disrupted: after each exit the core MM inventory is re-entered from
   scratch, which is where the extra gross loss comes from.
4. **The flat penalty punishes passive capacity and rewards *already-over-band* activity.** Because
   cost is per-ms-not-per-lot, extra lots are only cheap during time you are already paying for. That
   favours the aggressive-take / event-IOC scenarios (a2, a4) over resting over-band capacity: with
   passive capacity you pay a fresh ~6 ms of penalty for every fill, ~1 000 times a tape-second.

Recommendation: archive this scenario. `CAP_EXTRA` / `GUARD_EXTRA` should stay at 0 (and
`GUARD_EXTRA < CAP_EXTRA` should be treated as a footgun — it silently produces 20 000× penalty).
Incidental lead worth someone else's runner time: `EDGE_INC`/`EDGE2_INC` asymmetry costs no penalty
(215 vs 265) and was +1.7 k on local [0,900) but −2.6 % on the 5-fold WF, so it is fold-1-sensitive
and not a pass either.
