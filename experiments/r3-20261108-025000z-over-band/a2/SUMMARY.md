# a2 — strong-forecast over-band takes: verdict = archive

Agent a2. Scenario: IOC take beyond `MAX_POS` (`OVR_TAKE_EXTRA`, gated by `OVR_TAKE_TH` on the raw
take forecast, `OVR_TAKE_GATED` regime filter), over-band inventory held up to `OVR_HOLD_US` while
`sign*forecast >= OVR_HOLD_PRED`. Local screens on [0,900)/[1800,3600) (parity verified: 74175.1 = baseline),
then one runner round (5-fold expanding WF). Baselines: local [0,900) 74 175.05 / pen 265; runner 194 339.53 / pen 410.

## What was tried

Local [0,900) (baseline 74 175 / 265), selected rows:

| extra | TH | hold_us | hold_pred | gated | slip | local pnl | pen | ovr_takes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 50 | 1.0 | 10000 | 0.0 | 0 | 1 | -156 349 | 174 287 | 1006 |
| 50 | 1.0 | 0 (instant) | 0.0 | 0 | 1 | -64 923 | 79 867 | 1006 |
| 50 | 1.5 | 10000 | 0.0 | 1 (volatile) | 1 | -61 360 | 102 071 | 587 |
| 50 | 1.5 | 100000 | 0.5 | 1 | 1 | -376 498 | 437 942 | 457 |
| 50 | 2.5 | 10000 | 0.0 | 0 | 1 | 50 156 | 18 830 | 111 |
| 50 | 3.0 | 10000 | 0.0 | 0 | 1 | 65 554 | 6 763 | 37 |
| 20 | 3.0 | 10000 | 0.0 | 0 | 1 | 65 545 | 7 933 | 45 |
| 100 | 3.0 | 200000 | 1.0 | 0 | 1 | 31 346 | 45 606 | 24 |
| 100 | 4.0 | 200000 | 0.0 | 0 | 1 | 70 087 | 4 353 | 1 |

Runner round 1 (all 6, results.jsonl; baseline 194 339.53 / pen 410):

| name | params | total_pnl | pen | folds |
| --- | --- | --- | --- | --- |
| a2_r1_th25_calm_e50 | e50/TH2.5/h10k/calm-only | **186 300.11 (-4.1 %)** | 6 824 | [24 687, 33 680, 64 866, 24 604, 38 463] |
| a2_r1_th3_e100_h5k | e100/TH3/h5k | -21 006 | 118 140 | 3/5 folds negative |
| a2_r1_th3_e20_h10k | e20/TH3/h10k | -24 503 | 197 685 | 2/5 negative |
| a2_r1_th3_e50_h10k | e50/TH3/h10k | -29 351 | 172 418 | 2/5 negative |
| a2_r1_th3_e200_h10k | e200/TH3/h10k | -113 752 | 151 942 | 5/5 negative |
| a2_r1_th4_e100_h200k | e100/TH4/h200k | -224 123 | 423 913 | 5/5 negative |

## Best config

```json
{"OVR_TAKE_EXTRA": 50, "OVR_TAKE_TH": 2.5, "OVR_HOLD_US": 10000, "OVR_HOLD_PRED": 0.0, "OVR_TAKE_GATED": -1}
```
Runner total_pnl 186 300.11 (folds above), local [0,900) 74 125.1 / pen 315. Delta vs baseline **-4.1 %** — this is only the *least harmful* variant (nearly inert: almost no over-band take ever passes its gate); it still loses because holding baseline breaches for 10 ms multiplies the base penalty (6 824 vs 410). No config beat baseline anywhere.

## Verdict — this scenario cannot pay, and the arithmetic says why

1. **Realized edge per extra lot is ~0, not big.** The clean measurement: TH=4.0/extra=100 on [0,900) gave
   gross PnL (pnl+penalty) of 74 440.0 — *exactly* the baseline gross — with penalty 4 353 as pure loss.
   The strongest forecasts do not predict continued mid movement over the 10–100 ms it takes to hold and
   reprice extra lots; they mark a fair-value shift that the take at the touch already paid for.
2. **The cost to beat is linear in lots, the penalty is not the only term.** Round trip per extra lot =
   spread on the take + spread + UNWIND_SLIP on the IOC unwind ≈ 2–3 ticks, plus `10 × ms_over`. Break-even
   needs edge > ~2.5 ticks/lot + ms_over/lots — the forecast scale (TAKE_TH 0.85, extremes ~3–4) never clears it.
3. **Size does not amortize the flat penalty.** Raising extra to 200 keeps penalty/lot falling but adds
   spread round-trip 1:1 with lots and worsens adverse selection (e200 runner: -113 k vs e50: -29 k).
4. **Longer holds strictly hurt.** Every increase of OVR_HOLD_US raised penalty super-linearly
   (10k→200k at TH=3: pen 6.8 k→46 k local) because episodes that can't be unwound passively just sit
   over-band paying 10/ms; passive reducing-side quotes did not clear 100+ lots inside the hold.
5. **Where extreme forecasts are most frequent they are worst.** Volatile-regime gating (`OVR_TAKE_GATED:1`)
   and early WF folds (poorly calibrated pred ⇒ many spurious "strong" signals) are the disaster zones:
   -224 k and 12–27 k/fold penalties there. Calm-only gating survives only by doing almost nothing.

Recommendation: `archive` per the pre-fixed criterion. Over-band capacity is only worth pursuing via the
cheaper-exit scenarios (passive absorption / not getting over the band in the first place), not via
forecast takes that must cross the spread twice.
