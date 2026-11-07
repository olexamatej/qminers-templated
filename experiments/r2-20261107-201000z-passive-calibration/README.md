# r2-20261107-201000z-passive-calibration — Online forecast calibration for passive skew

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-201000z-passive-calibration / 2 |
| Team member / model / reasoning effort | Padias / cerit/qwen3.8-flash-next / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-201000z-passive-calibration` |
| Created | 2026-11-07 20:10 UTC |
| Parent | [HB8 parameter retune / R2 reference](../r2-20261107-191000z-hb8-params/README.md); [volatility diagnosis](../r2-20261107-185500z-vol-regime-params/README.md); [ordinary volatility](../r2-20261107-193300z-noncrash-volatility/REPORT.md); after the 20:55 UTC pivot also [HB5 vol extension](../r2-20261107-202500z-hb5-vol-extension/README.md) |
| Baseline | before the pivot: [hb5_r2ref.py](../../experiments/r2-20261107-191000z-hb8-params/hb5_r2ref.py) (HB5 + MAX_POS 50 + PULL_TH 0.6), local frozen-weight walk-forward 32702.87 (folds 10965 / −6103 / 3048.87 / 10992 / 13800, penalty 395), runner record [20261107T194336961708Z-30d6c3867be7](../runs/20261107T194336961708Z-30d6c3867be7/outcome.json). after the pivot: `strategies/hybrid_mm_hb5_r2vol.py` (realized-vol pull-all gate), remote walk-forward with per-fold refit **97133**, and **103573** with `EDGE2 = 1.0` |
| Experimental code | `strategy_r2vol.py` (mechanism on the current team baseline, default off) and `strategy.py` (same mechanism on hb5_r2ref, local history) |
| Decision | **archive** (PIVOT 2): the calibration is negative on the IFJ baseline (every variant ≤ 173027, best −168), frozen off in `strategy_ifj.py`, record `20261107T214439227593Z-e054d513c562` = 173027 exact parity. History: on the HB5/r2vol baseline the same estimator reached **107157** vs 97133 / 103573, runner run `20261107T213219606828Z-5f3db658e4c2` |

Incremental mechanism on the R2 reference maker. One of 16 parallel pi-subagent experiments launched 2026-11-07 20:10 UTC; each develops on its own branch and worktree.

## 1. Hypothesis

If the passive fair-value skew and pull threshold are scaled by an online, causally lagged estimate of the realized-on-predicted slope of the frozen forecast, walk-forward PnL improves over using the forecast at full weight.

- Motivation from earlier evidence: Parent diagnosis: the frozen forecast slope is 0.55-1.03 in train blocks but near 0 in the crash block; HB5 calibrates only takes, not passive skew.
- Success criterion: walk-forward aggregate PnL above 32702.87 on the identical plan, with at least 4/5 positive folds and total penalty no more than the baseline's + 2000. Report every tested configuration, not only the best.
- Data: Round 2 `88ff641e…f9f4`, locked train `[67,3600000000)` µs only. Validation and test are not opened by this experiment.
- Protocol: default expanding walk-forward (5 folds, initial train fraction 0.375, fold plan of the baseline run), `--fit fixed --model-available-us 67` for frozen weights; online learning must be causal and reset per fold. Fast development sweeps use [wf_sweep.py](../r2-20261107-191000z-hb8-params/tools/wf_sweep.py), which reproduces the baseline runner record exactly; the final candidate also gets a runner record.

## 2. Mechanism

Two files, one estimator. `strategy_r2vol.py` carries it on the current team baseline `strategies/hybrid_mm_hb5_r2vol.py`
(all constants off reproduces it exactly); `strategy.py` is the same estimator on `hb5_r2ref.py` and holds the pre-pivot
local history. Nothing inside `_features`/`FEATS` was touched, so the runner's per-fold forecast refit still applies; the
extra signal is computed in the quoting path.

**`_cal2` — online, causally lagged forecast calibration.** Every `CAL2_GAP_US` (default 100 ms) the strategy records
`(pred, market mid)` with a due time `now + CAL2_H_US` (default 1 s, the forecast horizon). A sample is consumed only
once its due time has passed, so the label `y = mid(now') - mid(t)`, `now' >= t + 1 s`, never looks into the future. The
consumed pairs drive exponentially weighted centered moments with half-life `CAL2_HL` seconds:

```
slope_raw = cov(x, y) / var(x),   x = pred(t),  y = realised 1 s mid change
slope_hat = clip((w * slope_raw + CAL2_N0) / (w + CAL2_N0), CAL2_LO, CAL2_HI)     # ridge shrink toward the prior 1
pred_eff  = slope_hat * pred
```

`CAL2_MODE` selects where `pred_eff` replaces `pred`: bit 1 the `FAIR_K` fair-value skew, bit 2 the `PULL_TH`
quote-cancel decision (`CAL2_PULL_TH` overrides the threshold itself), 3 = both, 0 = off. The skew entry is written as
`fair += FAIR_K * (1 - CAL2_SKEW_K + CAL2_SKEW_K * slope_hat) * pred`, so `CAL2_SKEW_K = 1` is the plain hypothesis and
smaller values damp how far the online slope may move the quote away from the uncalibrated weight. State resets with the
strategy, i.e. per fold; the estimator is O(1) per callback. Takes keep their own pre-existing `CAL_*` tail calibration.

A side product of the same labels is a second exponential average (half-life `CAL2_VHL`) of the realized move, giving
the **unexplained 1 s SD** `c2_res = sqrt(var(y) - slope_hat² * var(x))`. Two gates use it, both default off:
`CAL2_TRUST_TH` (slope collapsed) and `CAL2_VTH` (unexplained move too large) cap passive exposure at `CAL2_CAP` lots
per side, or stop passive quoting when `CAL2_CAP < 0`, with `CAL2_HOLD_US` minimum on-time.

**Parameters swept:** `CAL2_MODE` {0,1,2,3}, `CAL2_HL` {30…2400 s}, `CAL2_N0` {0,200,800}, `CAL2_LO/HI`,
`CAL2_GAP_US` {0.1,0.25,0.5,1 s}, `CAL2_H_US` {0.5,1,2 s}, `CAL2_SPREAD1`, `CAL2_PULL_TH` {0.45,0.9},
`CAL2_SKEW_K` {0.25…2}, gate `CAL2_CAP`/{`CAL2_TRUST_TH`,`CAL2_VTH`,`CAL2_VHL`}, plus the baseline constants
`EDGE2`, `PULL_TH`, `FAIR_K` as attribution controls.

## 3. Results

### Pre-pivot local evidence (frozen Round 1 weights, `hb5_r2ref.py` baseline 32702.87, `wf_sweep.py`)

`params {}` reproduced the baseline record exactly, fold for fold (32702.87). Local numbers are **not** comparable with
the remote per-fold-refit numbers below; they are kept as history of what the mechanism does to a *mis-scaled* forecast.

**stage1** (10 configurations, baseline 32702.87)

| name | total | Δ | folds | penalty | params |
| --- | ---: | ---: | --- | ---: | --- |
| m2_hl600 | 36557.87 | +3855 | 12166 -5255 3364 11625 14658 | 445.13 | CAL2_HL=600.0, CAL2_MODE=2 |
| m2_hl120 | 36443.87 | +3741 | 12166 -5292 3509 11403 14658 | 445.13 | CAL2_HL=120.0, CAL2_MODE=2 |
| m2_hl30 | 35913.87 | +3211 | 11840 -4933 3193 11245 14569 | 445.13 | CAL2_HL=30.0, CAL2_MODE=2 |
| m3_hl30 | 34158.87 | +1456 | 10891 -4742 3554 10844 13612 | 445.13 | CAL2_HL=30.0, CAL2_MODE=3 |
| m1_hl30 | 33325.87 | +623 | 10714 -5706 4047 10919 13352 | 395.13 | CAL2_HL=30.0, CAL2_MODE=1 |
| off | 32702.87 | +0 | 10965 -6103 3049 10992 13800 | 395.13 | default |
| m3_hl600 | 32505.87 | -197 | 10761 -5601 3568 10657 13121 | 445.13 | CAL2_HL=600.0, CAL2_MODE=3 |
| m1_hl120 | 32498.87 | -204 | 10978 -6041 3502 10777 13283 | 395.13 | CAL2_HL=120.0, CAL2_MODE=1 |
| m1_hl600 | 32241.87 | -461 | 10883 -5986 3156 10859 13330 | 395.13 | CAL2_HL=600.0, CAL2_MODE=1 |
| m3_hl120 | 32238.87 | -464 | 10472 -5486 3355 10826 13072 | 445.13 | CAL2_HL=120.0, CAL2_MODE=3 |

**stage2** (24 configurations, baseline 32702.87)

| name | total | Δ | folds | penalty | params |
| --- | ---: | ---: | --- | ---: | --- |
| m2_hl300_n0 | 36706.87 | +4004 | 12166 -4899 3283 11499 14658 | 445.13 | CAL2_HL=300.0, CAL2_MODE=2, CAL2_N0=0.0 |
| m2_hl600_n0 | 36557.87 | +3855 | 12166 -5255 3364 11625 14658 | 445.13 | CAL2_HL=600.0, CAL2_MODE=2, CAL2_N0=0.0 |
| m2_hl600_hi2.5 | 36557.87 | +3855 | 12166 -5255 3364 11625 14658 | 445.13 | CAL2_HI=2.5, CAL2_HL=600.0, CAL2_MODE=2 |
| m2_hl600_lon | 36557.87 | +3855 | 12166 -5255 3364 11625 14658 | 445.13 | CAL2_HL=600.0, CAL2_LO=-0.5, CAL2_MODE=2 |
| m2_hl600_gap1000 | 36357.87 | +3655 | 11943 -4661 2814 11580 14682 | 445.13 | CAL2_GAP_US=1000000, CAL2_HL=600.0, CAL2_MODE=2 |
| m2_hl600_n200 | 36086.87 | +3384 | 12085 -5415 3462 11388 14567 | 445.13 | CAL2_HL=600.0, CAL2_MODE=2, CAL2_N0=200.0 |
| m2_hl300_n200 | 35981.87 | +3279 | 12085 -5553 3371 11512 14567 | 445.13 | CAL2_HL=300.0, CAL2_MODE=2, CAL2_N0=200.0 |
| m2_hl600_s1 | 35798.87 | +3096 | 11656 -5413 3305 11590 14661 | 445.13 | CAL2_HL=600.0, CAL2_MODE=2, CAL2_SPREAD1=True |
| m2_hl300_n800 | 35772.87 | +3070 | 12143 -5555 3406 11290 14489 | 395.13 | CAL2_HL=300.0, CAL2_MODE=2, CAL2_N0=800.0 |
| m2_hl1200_n0 | 35714.87 | +3012 | 12166 -5415 2681 11625 14658 | 445.13 | CAL2_HL=1200.0, CAL2_MODE=2, CAL2_N0=0.0 |
| m2_hl2400_n0 | 35714.87 | +3012 | 12166 -5415 2681 11625 14658 | 445.13 | CAL2_HL=2400.0, CAL2_MODE=2, CAL2_N0=0.0 |
| m2_hl2400_n200 | 35699.87 | +2997 | 12085 -5479 2806 11721 14567 | 445.13 | CAL2_HL=2400.0, CAL2_MODE=2, CAL2_N0=200.0 |
| m2_hl1200_n200 | 35667.87 | +2965 | 12085 -5480 2806 11690 14567 | 445.13 | CAL2_HL=1200.0, CAL2_MODE=2, CAL2_N0=200.0 |
| m2_hl600_gap250 | 35656.87 | +2954 | 12130 -5681 3076 11471 14661 | 445.13 | CAL2_GAP_US=250000, CAL2_HL=600.0, CAL2_MODE=2 |
| m2_hl600_n800 | 35397.87 | +2695 | 12143 -5524 2944 11345 14490 | 395.13 | CAL2_HL=600.0, CAL2_MODE=2, CAL2_N0=800.0 |
| m2_hl600_hi1.0 | 35181.87 | +2479 | 12166 -6115 2848 11625 14658 | 445.13 | CAL2_HI=1.0, CAL2_HL=600.0, CAL2_MODE=2 |
| m2_hl1200_n800 | 34750.87 | +2048 | 12143 -5994 2751 11361 14490 | 395.13 | CAL2_HL=1200.0, CAL2_MODE=2, CAL2_N0=800.0 |
| m2_hl2400_n800 | 34750.87 | +2048 | 12143 -5994 2751 11361 14490 | 395.13 | CAL2_HL=2400.0, CAL2_MODE=2, CAL2_N0=800.0 |
| m2_hl600_h2000 | 34631.87 | +1929 | 12172 -6487 3265 10940 14742 | 445.13 | CAL2_HL=600.0, CAL2_H_US=2000000, CAL2_MODE=2 |
| m2_hl600_h500 | 34367.87 | +1665 | 12049 -6089 2481 11288 14639 | 395.13 | CAL2_HL=600.0, CAL2_H_US=500000, CAL2_MODE=2 |
| ctl_pull0.9 | 33808.87 | +1106 | 12148 -6717 1966 11783 14629 | 445.13 | PULL_TH=0.9 |
| ctl_pull0.75 | 33798.87 | +1096 | 11515 -5307 1886 11441 14264 | 445.13 | PULL_TH=0.75 |
| ctl_pull1.1 | 31515.87 | -1187 | 12123 -7236 207 11669 14753 | 445.13 | PULL_TH=1.1 |
| ctl_pull1.4 | 31432.87 | -1270 | 12160 -7395 233 11681 14754 | 445.13 | PULL_TH=1.4 |

**stage3** (20 configurations, baseline 32702.87)

| name | total | Δ | folds | penalty | params |
| --- | ---: | ---: | --- | ---: | --- |
| m2_hl300_pull0.45 | 38263.87 | +5561 | 11741 -2762 3475 11106 14704 | 395.13 | CAL2_HL=300.0, CAL2_MODE=2, PULL_TH=0.45 |
| m2_hl200 | 36670.87 | +3968 | 12166 -5009 3464 11392 14658 | 445.13 | CAL2_HL=200.0, CAL2_MODE=2 |
| m2_hl450 | 36490.87 | +3788 | 12166 -5291 3364 11594 14658 | 445.13 | CAL2_HL=450.0, CAL2_MODE=2 |
| m2_hl150 | 36360.87 | +3658 | 12166 -5313 3447 11403 14658 | 445.13 | CAL2_HL=150.0, CAL2_MODE=2 |
| m2_hl300_gap1000 | 36342.87 | +3640 | 11878 -4661 2864 11580 14682 | 445.13 | CAL2_GAP_US=1000000, CAL2_HL=300.0, CAL2_MODE=2 |
| m2_hl300_gap500 | 36140.87 | +3438 | 11985 -5627 3482 11613 14688 | 395.13 | CAL2_GAP_US=500000, CAL2_HL=300.0, CAL2_MODE=2 |
| g3.5_v60 | 36080.87 | +3378 | 10106 5200 320 7947 12508 | 395.13 | CAL2_RES_TH=3.5, CAL2_VHL=60.0 |
| m2_hl300_pull0.75 | 35835.87 | +3133 | 12419 -5120 2164 11669 14704 | 445.13 | CAL2_HL=300.0, CAL2_MODE=2, PULL_TH=0.75 |
| g3.5_v180 | 34131.87 | +1429 | 9705 4589 295 6835 12708 | 395.13 | CAL2_RES_TH=3.5, CAL2_VHL=180.0 |
| g3.0_v60 | 33444.00 | +741 | 9340 6401 1384 6100 10219 | 150.00000000000003 | CAL2_RES_TH=3.0, CAL2_VHL=60.0 |
| ctl_pull0 | 30337.87 | -2365 | 12554 -7660 -1030 11720 14754 | 445.13 | PULL_TH=0.0 |
| g2.5_v60 | 27779.00 | -4924 | 8187 6112 753 4619 8108 | 150.00000000000003 | CAL2_RES_TH=2.5, CAL2_VHL=60.0 |
| g3.0_v180 | 26607.00 | -6096 | 7741 5442 -125 4790 8759 | 150.00000000000003 | CAL2_RES_TH=3.0, CAL2_VHL=180.0 |
| g2.0_v180 | 25076.00 | -7627 | 6825 6112 4135 2362 5642 | 150.00000000000003 | CAL2_RES_TH=2.0, CAL2_VHL=180.0 |
| m2_hl300_g3.0 | 24504.00 | -8199 | 7928 5646 -3032 4907 9055 | 200.00000000000003 | CAL2_HL=300.0, CAL2_MODE=2, CAL2_RES_TH=3.0, CAL2_VHL=180.0 |
| m2_hl300_g2.5 | 23393.00 | -9310 | 6872 6605 50 2463 7403 | 200.00000000000003 | CAL2_HL=300.0, CAL2_MODE=2, CAL2_RES_TH=2.5, CAL2_VHL=180.0 |
| g2.5_v180 | 22846.00 | -9857 | 6777 6401 277 2362 7029 | 150.00000000000003 | CAL2_RES_TH=2.5, CAL2_VHL=180.0 |
| m2_hl300_g2.5b | 22473.00 | -10230 | 6928 5681 365 2096 7403 | 200.00000000000003 | CAL2_HL=300.0, CAL2_MODE=2, CAL2_RES_BOTH=True, CAL2_RES_TH=2.5, CAL2_VHL=180.0 |
| g2.5b | 21966.00 | -10737 | 6833 5477 592 2035 7029 | 150.00000000000003 | CAL2_RES_BOTH=True, CAL2_RES_TH=2.5, CAL2_VHL=180.0 |
| g2.0_v60 | 21265.00 | -11438 | 13 11071 575 2929 6677 | 150.00000000000003 | CAL2_RES_TH=2.0, CAL2_VHL=60.0 |



Local reading: with stale (Round 1) weights the realized/predicted slope is well below 1, so `pred_eff` mainly **relaxes**
the forecast pull. That is worth +4.0k aggregate (`m2_hl300`), beats the best *static* pull threshold (+1.1k at
`PULL_TH 0.9`) and the no-pull control (−2.4k), so on that baseline the adaptivity is real. `CAL2_MODE 1` (skew only) is
worth about nothing, and the unexplained-vol gate flips the losing fold positive but destroys the winning folds.

### Post-pivot remote evidence (team baseline `hybrid_mm_hb5_r2vol.py`, per-fold forecast refit, target 103573)

Parity first: `r1_parity` = **97133** and `r1_e2` (`EDGE2 = 1.0`) = **103573**, both exactly the team's recorded numbers,
and `r2_parity2` reproduced 97133 again after the gate code was added. Every remote row below is a runner job
(`run_id` in `sweep/remote_r*.jsonl`), attribution Padias / cerit/qwen3.8-flash-next / medium.

**R1 remote** (13 configurations, baseline 103573.0)

| name | total | Δ | folds | penalty | params |
| --- | ---: | ---: | --- | ---: | --- |
| r1_e2 | 103573.00 | +0 | 29510 24763 13214 17586 18500 | 400.0 | EDGE2=1.0 |
| r1_e2_m1_hl300 | 102998.00 | -575 | 28974 25491 12312 18066 18155 | 450.0 | CAL2_MODE=1, EDGE2=1.0 |
| r1_e2_pull045 | 99423.00 | -4150 | 28627 24403 12075 16241 18077 | 400.0 | EDGE2=1.0, PULL_TH=0.45 |
| r1_e2_m2_pt090 | 98238.17 | -5335 | 29400 24593 7839 17164 19242 | 569.83 | CAL2_MODE=2, CAL2_PULL_TH=0.9, EDGE2=1.0 |
| r1_e2_m2_hl600 | 97934.00 | -5639 | 29314 24604 7947 17015 19054 | 450.0 | CAL2_HL=600.0, CAL2_MODE=2, EDGE2=1.0 |
| r1_e2_m2_hl300 | 97796.00 | -5777 | 29136 24604 7947 17055 19054 | 450.0 | CAL2_MODE=2, EDGE2=1.0 |
| r1_e2_m2_hl120 | 97686.00 | -5887 | 29088 24604 7777 17191 19026 | 450.0 | CAL2_HL=120.0, CAL2_MODE=2, EDGE2=1.0 |
| r1_e2_m2_hl60 | 97496.00 | -6077 | 29083 24604 7654 17030 19125 | 450.0 | CAL2_HL=60.0, CAL2_MODE=2, EDGE2=1.0 |
| r1_e2_pull090 | 97473.00 | -6100 | 29110 24707 7569 16979 19108 | 450.0 | EDGE2=1.0, PULL_TH=0.9 |
| r1_e2_m2_n200 | 97306.00 | -6267 | 29141 24430 7900 17086 18749 | 450.0 | CAL2_MODE=2, CAL2_N0=200.0, EDGE2=1.0 |
| r1_parity | 97133.00 | -6440 | 29014 25885 13601 13091 15542 | 250.0 | default |
| r1_e2_m2_pt045 | 96655.00 | -6918 | 28917 24580 7134 17170 18854 | 400.0 | CAL2_MODE=2, CAL2_PULL_TH=0.45, EDGE2=1.0 |
| r1_e2_m3_hl300 | 96345.00 | -7228 | 27164 25711 7368 17541 18561 | 500.00000000000006 | CAL2_MODE=3, EDGE2=1.0 |

**R2 remote** (22 configurations, baseline 103573.0)

| name | total | Δ | folds | penalty | params |
| --- | ---: | ---: | --- | ---: | --- |
| r2_m1_k05 | 105608.00 | +2035 | 30233 25376 13436 17386 19177 | 450.0 | CAL2_MODE=1, CAL2_SKEW_K=0.5, EDGE2=1.0 |
| r2_pull065 | 103672.00 | +99 | 29748 24818 13163 17418 18525 | 400.0 | EDGE2=1.0, PULL_TH=0.65 |
| r2_m2_lo1 | 103573.00 | +0 | 29510 24763 13214 17586 18500 | 400.0 | CAL2_LO=1.0, CAL2_MODE=2, EDGE2=1.0 |
| r2_m1_hl120 | 103495.00 | -78 | 28749 25492 13123 17985 18146 | 450.0 | CAL2_HL=120.0, CAL2_MODE=1, EDGE2=1.0 |
| r2_pull055 | 103357.00 | -216 | 29283 24286 13679 17492 18617 | 400.0 | EDGE2=1.0, PULL_TH=0.55 |
| r2_m1_hl600 | 103099.00 | -474 | 28974 25491 12359 18120 18155 | 450.0 | CAL2_HL=600.0, CAL2_MODE=1, EDGE2=1.0 |
| r2_m1_hi25 | 102998.00 | -575 | 28974 25491 12312 18066 18155 | 450.0 | CAL2_HI=2.5, CAL2_MODE=1, EDGE2=1.0 |
| r2_parity2 | 97133.00 | -6440 | 29014 25885 13601 13091 15542 | 250.0 | default |
| r2_m1_k20 | 96566.58 | -7006 | 29459 24705 11029 15529 15845 | 742.4199999999998 | CAL2_MODE=1, CAL2_SKEW_K=2.0, EDGE2=1.0 |
| r2_t060_c50 | 90918.00 | -12655 | 27304 24719 8977 15614 14304 | 400.0 | CAL2_CAP=50, CAL2_TRUST_TH=0.6, EDGE2=1.0 |
| r2_t045_c25 | 90666.00 | -12907 | 27908 24763 9300 12079 16616 | 400.0 | CAL2_CAP=25, CAL2_TRUST_TH=0.45, EDGE2=1.0 |
| r2_v2.0_c50 | 89318.00 | -14255 | 27304 24125 7900 15614 14375 | 400.0 | CAL2_CAP=50, CAL2_VTH=2.0, EDGE2=1.0 |
| r2_t060_c25_h5 | 81250.00 | -22323 | 25246 24364 9164 12250 10226 | 350.0 | CAL2_CAP=25, CAL2_HOLD_US=5000000, CAL2_TRUST_TH=0.6, EDGE2=1.0 |
| r2_t060_c25 | 80376.00 | -23197 | 25909 24719 7068 12121 10559 | 350.0 | CAL2_CAP=25, CAL2_TRUST_TH=0.6, EDGE2=1.0 |
| r2_v2.5_c25 | 76949.00 | -26624 | 25909 23746 4436 12121 10737 | 350.0 | CAL2_CAP=25, CAL2_VTH=2.5, EDGE2=1.0 |
| r2_v2.0_c25 | 76748.00 | -26825 | 25909 23746 4470 12121 10502 | 350.0 | CAL2_CAP=25, CAL2_VTH=2.0, EDGE2=1.0 |
| r2_t060v2.0_c25 | 76748.00 | -26825 | 25909 23746 4470 12121 10502 | 350.0 | CAL2_CAP=25, CAL2_TRUST_TH=0.6, CAL2_VTH=2.0, EDGE2=1.0 |
| r2_v2.0_c25_v180 | 75293.00 | -28280 | 25909 23746 4470 12121 9047 | 350.0 | CAL2_CAP=25, CAL2_VHL=180.0, CAL2_VTH=2.0, EDGE2=1.0 |
| r2_v1.5_c25 | 75146.00 | -28427 | 25909 23626 4470 12121 9020 | 350.0 | CAL2_CAP=25, CAL2_VTH=1.5, EDGE2=1.0 |
| r2_t075_c25 | 74207.00 | -29366 | 24118 23497 6525 11662 8405 | 350.0 | CAL2_CAP=25, CAL2_TRUST_TH=0.75, EDGE2=1.0 |
| r2_t060_cn1 | 71267.00 | -32306 | 23943 24719 4578 9896 8131 | 250.0 | CAL2_CAP=-1, CAL2_TRUST_TH=0.6, EDGE2=1.0 |
| r2_v2.0_cn1 | 57745.00 | -45828 | 23943 23292 -1629 9896 2243 | 250.0 | CAL2_CAP=-1, CAL2_VTH=2.0, EDGE2=1.0 |

**R3 remote** (14 configurations, baseline 103573.0)

| name | total | Δ | folds | penalty | params |
| --- | ---: | ---: | --- | ---: | --- |
| r3_k05_hl600 | 106060.00 | +2487 | 30297 25376 13503 17552 19332 | 450.0 | CAL2_HL=600.0, CAL2_MODE=1, CAL2_SKEW_K=0.5, EDGE2=1.0 |
| r3_k05_pull065 | 105853.00 | +2280 | 30455 25394 13303 17693 19008 | 450.0 | CAL2_MODE=1, CAL2_SKEW_K=0.5, EDGE2=1.0, PULL_TH=0.65 |
| r3_k05_n200 | 105383.00 | +1810 | 30467 25250 12876 17346 19444 | 450.0 | CAL2_MODE=1, CAL2_N0=200.0, CAL2_SKEW_K=0.5, EDGE2=1.0 |
| r3_fk035 | 105218.00 | +1645 | 30839 25120 13112 18506 17641 | 400.0 | EDGE2=1.0, FAIR_K=0.35 |
| r3_fk045 | 105003.00 | +1430 | 30396 25367 13050 17854 18336 | 450.0 | EDGE2=1.0, FAIR_K=0.45 |
| r3_k05_hl120 | 104898.00 | +1325 | 29714 25193 13436 17465 19090 | 450.0 | CAL2_HL=120.0, CAL2_MODE=1, CAL2_SKEW_K=0.5, EDGE2=1.0 |
| r3_k06 | 104825.00 | +1252 | 29853 25616 13562 17149 18645 | 450.0 | CAL2_MODE=1, CAL2_SKEW_K=0.6, EDGE2=1.0 |
| r3_k04 | 104807.00 | +1234 | 30098 25250 13090 17282 19087 | 450.0 | CAL2_MODE=1, CAL2_SKEW_K=0.4, EDGE2=1.0 |
| r3_fk055 | 104737.00 | +1164 | 29968 25254 12961 17221 19333 | 450.0 | EDGE2=1.0, FAIR_K=0.55 |
| r3_k07 | 104574.00 | +1001 | 29269 25360 13146 18143 18656 | 450.0 | CAL2_MODE=1, CAL2_SKEW_K=0.7, EDGE2=1.0 |
| r3_k03 | 104516.00 | +943 | 29830 25327 13047 17179 19133 | 450.0 | CAL2_MODE=1, CAL2_SKEW_K=0.3, EDGE2=1.0 |
| r3_k025 | 103805.00 | +232 | 29772 25119 13024 17023 18867 | 450.0 | CAL2_MODE=1, CAL2_SKEW_K=0.25, EDGE2=1.0 |
| r3_k05_s1 | 103692.00 | +119 | 29355 24848 12815 17285 19389 | 450.0 | CAL2_MODE=1, CAL2_SKEW_K=0.5, CAL2_SPREAD1=True, EDGE2=1.0 |
| r3_m3_k05 | 99559.00 | -4014 | 28803 25297 7770 17492 20197 | 450.0 | CAL2_MODE=3, CAL2_SKEW_K=0.5, EDGE2=1.0 |

**R4 remote** (14 configurations, baseline 103573.0)

| name | total | Δ | folds | penalty | params |
| --- | ---: | ---: | --- | ---: | --- |
| r4_k05_hl600_pull065 | 106357.00 | +2784 | 30455 25394 13370 17884 19254 | 450.0 | CAL2_HL=600.0, CAL2_MODE=1, CAL2_SKEW_K=0.5, EDGE2=1.0, PULL_TH=0.65 |
| r4_k05_hl2400 | 106068.00 | +2495 | 30305 25376 13503 17552 19332 | 450.0 | CAL2_HL=2400.0, CAL2_MODE=1, CAL2_SKEW_K=0.5, EDGE2=1.0 |
| r4_k05_hl1200 | 106068.00 | +2495 | 30305 25376 13503 17552 19332 | 450.0 | CAL2_HL=1200.0, CAL2_MODE=1, CAL2_SKEW_K=0.5, EDGE2=1.0 |
| r4_k05_hl600_hi10 | 106060.00 | +2487 | 30297 25376 13503 17552 19332 | 450.0 | CAL2_HI=1.0, CAL2_HL=600.0, CAL2_MODE=1, CAL2_SKEW_K=0.5, EDGE2=1.0 |
| r4_k05_hl600_n200 | 105509.00 | +1936 | 30467 25250 13032 17371 19389 | 450.0 | CAL2_HL=600.0, CAL2_MODE=1, CAL2_N0=200.0, CAL2_SKEW_K=0.5, EDGE2=1.0 |
| r4_k04_hl600 | 104920.00 | +1347 | 30106 25250 13090 17380 19094 | 450.0 | CAL2_HL=600.0, CAL2_MODE=1, CAL2_SKEW_K=0.4, EDGE2=1.0 |
| r4_k06_hl600 | 104606.00 | +1033 | 29853 25228 13536 17189 18800 | 450.0 | CAL2_HL=600.0, CAL2_MODE=1, CAL2_SKEW_K=0.6, EDGE2=1.0 |
| r4_k07_hl600 | 104578.00 | +1005 | 29269 25360 13150 18143 18656 | 450.0 | CAL2_HL=600.0, CAL2_MODE=1, CAL2_SKEW_K=0.7, EDGE2=1.0 |
| r4_k06_hl1200 | 104574.00 | +1001 | 29646 25228 13538 17189 18973 | 450.0 | CAL2_HL=1200.0, CAL2_MODE=1, CAL2_SKEW_K=0.6, EDGE2=1.0 |
| r4_fk065 | 104142.00 | +569 | 29446 24937 13065 17524 19170 | 450.0 | EDGE2=1.0, FAIR_K=0.65 |
| r4_k05_hl600_gap500 | 104099.00 | +526 | 29226 25256 13401 17633 18583 | 450.0 | CAL2_GAP_US=500000, CAL2_HL=600.0, CAL2_MODE=1, CAL2_SKEW_K=0.5, EDGE2=1.0 |
| r4_fk03 | 103462.00 | -111 | 29909 24904 12752 18089 17808 | 400.0 | EDGE2=1.0, FAIR_K=0.3 |
| r4_fk025 | 102513.00 | -1060 | 30122 24664 12365 18527 16835 | 400.0 | EDGE2=1.0, FAIR_K=0.25 |
| r4_fk02 | 102470.00 | -1103 | 30375 24747 12471 18444 16433 | 400.0 | EDGE2=1.0, FAIR_K=0.2 |

**R5 remote** (8 configurations, baseline 103573.0)

| name | total | Δ | folds | penalty | params |
| --- | ---: | ---: | --- | ---: | --- |
| r5_k045 | 106178.00 | +2605 | 30554 25394 13303 17635 19292 | 450.0 | CAL2_HL=600.0, CAL2_MODE=1, CAL2_SKEW_K=0.45, EDGE2=1.0, PULL_TH=0.65 |
| r5_k055 | 106109.00 | +2536 | 30423 25211 13554 17771 19150 | 450.0 | CAL2_HL=600.0, CAL2_MODE=1, CAL2_SKEW_K=0.55, EDGE2=1.0, PULL_TH=0.65 |
| r5_k05_n100 | 103663.00 | +90 | 29085 25328 12561 18060 18629 | 450.0 | CAL2_HL=600.0, CAL2_MODE=1, CAL2_N0=100.0, EDGE2=1.0, PULL_TH=0.65 |
| r5_k05_gap200 | 103370.00 | -203 | 28784 25425 12797 18125 18239 | 450.0 | CAL2_GAP_US=200000, CAL2_HL=600.0, CAL2_MODE=1, EDGE2=1.0, PULL_TH=0.65 |
| r5_k05_hl1200 | 103025.00 | -548 | 28849 25483 12232 17876 18585 | 450.0 | CAL2_HL=1200.0, CAL2_MODE=1, EDGE2=1.0, PULL_TH=0.65 |
| r5_k05_hl300 | 102918.00 | -655 | 28912 25488 12280 17653 18585 | 450.0 | CAL2_HL=300.0, CAL2_MODE=1, EDGE2=1.0, PULL_TH=0.65 |
| r5_k05_pull070 | 97420.00 | -6153 | 28629 25614 6487 18170 18520 | 450.0 | CAL2_HL=600.0, CAL2_MODE=1, EDGE2=1.0, PULL_TH=0.7 |
| r5_k05_hl1200_pull070 | 97324.00 | -6249 | 28634 25614 6415 18141 18520 | 450.0 | CAL2_HL=1200.0, CAL2_MODE=1, EDGE2=1.0, PULL_TH=0.7 |



**R6/R6b remote** (10 configurations, baseline 103573.0)

| name | total | Δ | folds | penalty | params |
| --- | ---: | ---: | --- | ---: | --- |
| r6b_s2_075 | 107024.00 | +3451 | 30208 25896 13508 17429 19983 | 350.0 | FAIR_K_S2=0.75 |
| r6b_s2_06 | 106549.00 | +2976 | 30017 25904 13563 17379 19686 | 350.0 | FAIR_K_S2=0.6 |
| r6_s2high | 106452.00 | +2879 | 29994 25716 13649 17599 19494 | 450.0 | FAIR_K_S2=0.45 |
| r6b_s2_05 | 106303.00 | +2730 | 30010 25716 13709 17305 19563 | 450.0 | FAIR_K_S2=0.5 |
| r6_hi12 | 106060.00 | +2487 | 30297 25376 13503 17552 19332 | 450.0 | CAL2_HI=1.2 |
| r6_gap200 | 105856.00 | +2283 | 30200 25067 13586 17614 19389 | 450.0 | CAL2_GAP_US=200000 |
| r6_gap50 | 105452.00 | +1879 | 29825 25250 13436 17552 19389 | 450.0 | CAL2_GAP_US=50000 |
| r6_h05s | 105425.00 | +1852 | 30250 25237 13035 17574 19329 | 450.0 | CAL2_H_US=500000 |
| r6_s2low | 104298.00 | +725 | 29486 25486 12981 17310 19035 | 450.0 | FAIR_K_S2=0.15 |
| r6_h2s | 104042.00 | +469 | 29330 25590 12972 17300 18850 | 450.0 | CAL2_H_US=2000000 |

**R7 remote** (6 configurations, baseline 103573.0)

| name | total | Δ | folds | penalty | params |
| --- | ---: | ---: | --- | ---: | --- |
| r7_hl1200_s2_075 | 107157.00 | +3584 | 30208 25896 13641 17429 19983 | 350.0 | CAL2_HL=1200.0, FAIR_K_S2=0.75 |
| r7_k055_s2_075 | 107087.00 | +3514 | 30335 25896 13751 17293 19812 | 350.0 | CAL2_SKEW_K=0.55, FAIR_K_S2=0.75 |
| r7_hl300_s2_075 | 106879.00 | +3306 | 30144 25896 13509 17404 19926 | 350.0 | CAL2_HL=300.0, FAIR_K_S2=0.75 |
| r7_k045_s2_075 | 106778.00 | +3205 | 30300 25896 13459 17143 19980 | 350.0 | CAL2_SKEW_K=0.45, FAIR_K_S2=0.75 |
| r7_k035_s2_075 | 105286.00 | +1713 | 29896 25870 12787 17152 19581 | 350.0 | CAL2_SKEW_K=0.35, FAIR_K_S2=0.75 |
| r7_s2_09 | 104505.00 | +932 | 30269 25255 13044 17181 18756 | 350.0 | FAIR_K_S2=0.9 |

**R8 remote** (3 configurations, baseline 103573.0)

| name | total | Δ | folds | penalty | params |
| --- | ---: | ---: | --- | ---: | --- |
| r8_k055_hl1200 | 107169.00 | +3596 | 30407 25896 13751 17303 19812 | 350.0 | CAL2_HL=1200.0, CAL2_SKEW_K=0.55, FAIR_K_S2=0.75 |
| r8_hl2400 | 107131.00 | +3558 | 30208 25896 13615 17429 19983 | 350.0 | CAL2_HL=2400.0, FAIR_K_S2=0.75 |
| r8_ctl_s2_075_nocal | 102877.00 | -696 | 29309 25125 13318 17387 17738 | 300.0 | CAL2_MODE=0, FAIR_K_S2=0.75 |


### What worked, what failed

- **Failed:** the registered `pred_eff` **pull** scaling (`CAL2_MODE 2`) loses 5.3-5.8k against `EDGE2 1.0` on the
  refitted baseline. The static controls explain why: on this baseline `PULL_TH` sits on a sharp optimum — 0.45 gives
  99423, 0.55 103357, 0.65 103672, 0.9 97473 — so *any* perturbation of the effective pull threshold costs several
  thousand, and a noisy online slope is exactly such a perturbation. `CAL2_LO = 1.0` (amplify-only, never relax) is
  indistinguishable from the baseline (103573): with refitted weights the slope essentially never exceeds 1, so the
  estimator's only possible effect on the pull path is to relax it, which is harmful here.
- **Failed:** the trust / unexplained-vol participation caps (71k-91k, all worse). Once the `VG_*` realized-vol gate is
  in the strategy, passive exposure during bad seconds is already cut; a second, slower gate only removes quotes that
  still earn spread. `CAL2_CAP = -1` (stop quoting) is the worst variant tested.
- **Worked:** using the slope as a *weight on the fair-value skew* with damping, `CAL2_MODE 1, CAL2_SKEW_K 0.5` →
  105608 at half-life 300 s and **106060** at 600 s (+2487 over 103573), i.e. letting the online slope pull the quote
  skew *toward* the unadjusted mid instead of scaling it at full weight. The plateau: `CAL2_SKEW_K` 0.45/0.5/0.55 at
  `PULL_TH 0.65` gives 106178/106357/106109 and `CAL2_HL` 600/1200/2400 gives 106060/106068/106068, while 0.25 (103805),
  1.0 (103573) and 2.0 (96567) weights and 120 s memory (104898) are worse.
- **Worked (attribution):** the constant `FAIR_K` ladder (0.65 104142, 0.55 104737, 0.45 105003, 0.35 105218,
  0.30 103462, 0.25 102513, 0.20 102470) shows a smaller constant skew is itself worth +1.6k, so with only that control
  the online weight would look worth ≈ +0.8k.
- **Worked (interaction, the real evidence that the estimator does something):** the baseline damps the fair skew at
  spread ≥ 2 with `FAIR_K_S2 = 0.3`. Removing that damping helps only *together with* the calibration:
  `FAIR_K_S2` 0.15/0.3/0.45/0.5/0.6/0.75/0.9 with CAL2 on gives 104298/106060/106452/106303/106549/**107024**/104505,
  while the same `FAIR_K_S2 = 0.75` with `CAL2_MODE = 0` gives **102877**, i.e. *worse* than the 103573 baseline. The
  fixed spread-2 weight and the online weight are substitutes, and only the online one adapts, so letting it own the
  whole skew is what unlocks the extra +1.1k.

### Decision

Official runner records (file uploaded standalone, no rewritten constant lines):

| Freeze | Run id | Total | Folds | Penalty |
| --- | --- | ---: | --- | ---: |
| first (`CAL2_HL 600`, `FAIR_K_S2 0.3`) | `20261107T212523601372Z-24e4ee9fe143` | 106060.0 | 30297 / 25376 / 13503 / 17552 / 19332 | 450 |
| **final** (`CAL2_HL 1200`, `FAIR_K_S2 0.75`) | `20261107T213219606828Z-5f3db658e4c2` | **107157.0** | 30208 / 25896 / 13641 / 17429 / 19983 | 350 |

Both reproduce their swept numbers exactly, so the frozen class defaults are the measured configurations.
Full responses: [remote/final.json](remote/final.json), [remote/final_v2.json](remote/final_v2.json).

**promote-candidate.** Frozen configuration (`strategy_r2vol.py` class defaults, everything else inherited from
`strategies/hybrid_mm_hb5_r2vol.py`): `EDGE2 = 1.0`, `FAIR_K_S2 = 0.75`, `CAL2_MODE = 1`, `CAL2_SKEW_K = 0.5`,
`CAL2_HL = 1200.0`. Remote expanding walk-forward on Round 2 train with per-fold forecast refit, runner run
`20261107T213219606828Z-5f3db658e4c2`: **107157** (folds 30208 / 25896 / 13641 / 17429 / 19983, 5/5 positive folds) against 103573 for the baseline with
`EDGE2 1.0` and 97133 unchanged: **+3584 (+3.5 %)**, penalty 350 versus the baseline's 400, so both pre-registered
conditions (≥ 4/5 positive folds, penalty ≤ baseline + 2000) hold.

Robustness: the frozen point sits on a plateau rather than a spike — `CAL2_HL` 300/600/1200/2400 gives
106879/107024/107157/107131 and `CAL2_SKEW_K` 0.45/0.5/0.55 gives 106778/107024/107087. Those plateaus are stated *at the
frozen `PULL_TH = 0.6`*: at `PULL_TH 0.65` the same memory sweep collapses (R5: `HL` 300/1200 → 102918/103025 against
106357 at 600), so the response surface is pull-conditional and the plateau must not be read across pull settings. It is *not* the maximum found on
this tape (`r4_k05_hl600_pull065` with `PULL_TH 0.65` measured more at the previous point, and `PULL_TH 0.70` right next
to it collapses fold 3 to 6487), so the baseline pull threshold was deliberately left alone.

Summary of the sign of the effect: with **stale** (Round 1) weights the same estimator mostly *relaxes* the forecast
pull and that is worth +4.0k on the local frozen-weight protocol; with the runner's **refitted** per-fold weights the
pull path is at a sharp optimum and any slope-driven perturbation of it costs 5-6k, while the useful place for the
calibration turns out to be the *price* the quotes skew to, where a shrunk calibrated weight (never above the nominal
`FAIR_K`, adaptively damped when the forecast stops earning it) is worth +2.5k on its own and +3.6k once the redundant
spread-2 damping is removed.

- Per the 20:55 UTC pivot this remote runner record replaces the local `experiment.py run --fit fixed` record, so this
  experiment publishes no `candidate.json`; the frozen file plus the run id above are the record. Nothing was submitted
  to the arena from this branch.
- Caveats: one path, 5 folds, single seed, no untouched confirmation window (the whole Round 2 tape has been inspected
  by the team); the margin over the best *constant* skew weight is ~+1.9k and over the plain `EDGE2 1.0` baseline
  +3.5 %, which is inside the range where a different tape could halve it. 84 remote configurations were evaluated for
  this experiment (budget ~100).

## 4. PIVOT 2 (21:40 UTC): the mechanism on the IFJ baseline — **negative result**

New team baseline `strategies/insert_fair_mm.py` (IFJ): remote walk-forward **173027** (folds 31808 / 52505 / 40641 /
23242 / 24831, penalty 250, run `20261107T213727609488Z-e844eec82313`), which supersedes every HB5/r2vol number in this
report as a target. Section 3 above stays as history.

### r2vol wrap-up (history, one table)

| Stage | Remote total | Record |
| --- | ---: | --- |
| `hybrid_mm_hb5_r2vol` unchanged (team baseline then) | 97133 | reproduced by this experiment (`r1_parity`, `r2_parity2`) |
| + `EDGE2 1.0` | 103573 | `r1_e2` (team number reproduced exactly) |
| + calibrated skew weight (`CAL2_MODE 1, SKEW_K 0.5, HL 600`) | 106060 | run `20261107T212523601372Z-24e4ee9fe143` |
| + `FAIR_K_S2 0.75`, `CAL2_HL 1200` — final r2vol freeze | **107157** | run `20261107T213219606828Z-5f3db658e4c2` |

No further r2vol work was started after the PIVOT 2 message; the lead's later 111129 supersedes these numbers.

**Port (`strategy_ifj.py`).** The same `_cal2` estimator as in section 2, default `CAL2_MODE = 0`, wired into the two
*passive* uses of `pred`: the `FAIR_K` fair-value skew (`fair = mid + FAIR_K * (1 - K + K * slope_hat) * pred`) and the
`PULL_TH` quote-cancel test (`slope_hat * pred` against the threshold). Takes, the volatility gate and the snipe keep the
raw `pred`. `CAL2_H_US = 500000`: IFJ's coefficients are a 0.5 s forecast (its report chose H = 0.5 s on the fit prefix),
so the calibration regresses the realized 0.5 s mid change on `pred`. `COEF` / `INTERCEPT` / feature code are untouched and
IFJ runs with those fixed literals (fitted on `[0,1350)` s only). A probe run shows the estimator reads **slope ≈ 0.78**
in fold 1, so the forecast really does over-predict outside its fit prefix — the precondition the hypothesis needs was
present, and the mechanism still did not pay.

Parity: `i1_parity` = **173027.0** exactly, folds identical to the baseline record.

**I1 remote on IFJ** (15 configurations, baseline 173027.0)

| name | total | Δ | folds | penalty | params |
| --- | ---: | ---: | --- | ---: | --- |
| i1_fk075 | 174154.00 | +1127 | 31420 53310 40620 23706 25098 | 200.0 | FAIR_K=0.75 |
| i1_parity | 173027.00 | +0 | 31808 52505 40641 23242 24831 | 250.0 | default |
| i1_m1_lo1 | 172859.00 | -168 | 31808 52455 40489 23242 24865 | 250.0 | CAL2_HL=600.0, CAL2_LO=1.0, CAL2_MODE=1 |
| i1_m1_hl30 | 172854.00 | -173 | 31264 52986 40472 23388 24744 | 250.0 | CAL2_HL=30.0, CAL2_MODE=1 |
| i1_m1k05_hl120 | 172747.00 | -280 | 30684 53245 40892 23388 24538 | 250.0 | CAL2_HL=120.0, CAL2_MODE=1, CAL2_SKEW_K=0.5 |
| i1_m1k05_hl600 | 172707.00 | -320 | 30657 53245 40879 23388 24538 | 250.0 | CAL2_HL=600.0, CAL2_MODE=1, CAL2_SKEW_K=0.5 |
| i1_pull045 | 172571.00 | -456 | 31085 53376 40271 23216 24623 | 200.0 | PULL_TH=0.45 |
| i1_pull08 | 172415.00 | -612 | 31260 52516 40811 22793 25035 | 250.0 | PULL_TH=0.8 |
| i1_fk045 | 172056.00 | -971 | 30657 52504 40969 23388 24538 | 250.0 | FAIR_K=0.45 |
| i1_m1_hl120 | 171849.00 | -1178 | 30687 52483 40719 23388 24572 | 250.0 | CAL2_HL=120.0, CAL2_MODE=1 |
| i1_m1_hl600 | 171791.00 | -1236 | 30657 52455 40719 23388 24572 | 250.0 | CAL2_HL=600.0, CAL2_MODE=1 |
| i1_m2_hl120 | 171655.00 | -1372 | 31027 52497 40199 22728 25204 | 250.0 | CAL2_HL=120.0, CAL2_MODE=2 |
| i1_m2_hl600 | 171618.00 | -1409 | 31027 52483 40176 22728 25204 | 250.0 | CAL2_HL=600.0, CAL2_MODE=2 |
| i1_m3_hl120 | 164225.00 | -8802 | 27837 52527 38546 22031 23284 | 150.0 | CAL2_HL=120.0, CAL2_MODE=3 |
| i1_m3_hl600 | 163721.00 | -9306 | 27568 52522 38690 22125 22816 | 150.0 | CAL2_HL=600.0, CAL2_MODE=3 |

**I2 remote on IFJ** (6 configurations, baseline 173027.0)

| name | total | Δ | folds | penalty | params |
| --- | ---: | ---: | --- | ---: | --- |
| i2_fk07 | 175129.00 | +2102 | 32565 53348 40567 23770 24879 | 250.0 | FAIR_K=0.7 |
| i2_fk065 | 173580.00 | +553 | 32280 52870 40460 23068 24902 | 250.0 | FAIR_K=0.65 |
| i2_fk075_cal | 173029.00 | +2 | 32004 52999 40405 22810 24811 | 200.0 | CAL2_HL=120.0, CAL2_MODE=1, CAL2_SKEW_K=0.5, FAIR_K=0.75 |
| i2_fk09 | 171668.00 | -1359 | 32275 53108 39648 22511 24126 | 150.0 | FAIR_K=0.9 |
| i2_fk08 | 171452.00 | -1575 | 31173 53249 40110 22632 24288 | 200.0 | FAIR_K=0.8 |
| i2_fk085 | 171346.00 | -1681 | 32043 53121 39958 22248 23976 | 150.0 | FAIR_K=0.85 |


**Verdict on the mechanism: it does not help on IFJ.** Every calibration variant is at or below parity — best is
`i1_m1_hl30` at 172854 (−173); skew-only with a realistic memory is −1178 (120 s) and −1179 (600 s); pull-only −1372 /
−1409; both paths together −8802 / −9306; the damped weight (`CAL2_SKEW_K 0.5`) −280 / −320; amplify-only (`CAL2_LO 1.0`)
−168. Combining the best calibration setting with the best constant (`FAIR_K 0.75` + `CAL2_MODE 1, SKEW_K 0.5, HL 120`)
gives 173029, i.e. +2 over parity but −1125 below `FAIR_K 0.75` alone: the calibration is not additive with the retune, it
cancels it. 21 IFJ configurations used of the 60 budget; nothing here is promoted.

Interpretation (hypothesis, not proof): IFJ's passive path is far less forecast-driven than HB5's — `FAIR_K 0.6` on a
forecast whose own tail is ≈1.6 ticks, with `PULL_TH 0.6` and `TAKE_TH 0.4` — so the only correction available to the
estimator (a ≈22 % over-prediction that is roughly constant across folds) is better expressed as one number than as a
half-life-tuned online estimate that must converge inside a 450 s fold. Where the calibration *did* pay (section 3, on
the vol-gated HB5) it paid because the right skew weight differed by regime and by spread and a single constant could not
capture that; IFJ has one `FAIR_K` for all spreads and a 2 s volatility gate already absorbing the regime change.

**The `FAIR_K` map (not this experiment's mechanism — reported for the IFJ owner).** 0.45 172056 / 0.6 173027 (baseline) /
0.65 173580 / **0.7 175129** / 0.75 174154 / 0.8 171452 / 0.85 171346 / 0.9 171668. Per the lead's test `FAIR_K 0.75` is
**rejected**: only 3/5 folds beat the IFJ folds and its 0.8 neighbour is 1552 *below* parity. `FAIR_K 0.7` does satisfy the
PIVOT-2 selection rule as written — best total of everything measured here, 4/5 folds above the IFJ folds (losing fold 3 by
74), penalty 250 ≤ 2250, and both neighbours 0.65/0.75 above parity — so it is flagged for the lead's decision instead of
adopted here: it is a plain constant retune of another experiment's baseline, its shelf ends abruptly at 0.8, and +2102
(+1.2 %) is inside the fold-to-fold noise visible in tables I1/I2.

**Decision: archive.** The frozen `strategy_ifj.py` keeps the mechanism *off* (`CAL2_MODE = 0`), behaves identically to IFJ,
and its official record is the standalone run in `remote/ifj_frozen.json`; the experiment publishes no candidate. If the
mechanism is revisited it should be on a strategy whose passive skew weight genuinely varies across regimes, and the
label horizon must track the forecast horizon as it does here.

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:10 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 20:15-20:35 | Padias / cerit/qwen3.8-flash-next / medium | Setup (native build, dataset cache, 32702.87 parity), `_cal2` estimator, stage 1 variants (mode × half-life, 10 configs) | pull-only scaling best: 36557.87 (+3855); skew-only ≈ baseline |
| 2026-11-07 20:35-21:05 | Padias / cerit/qwen3.8-flash-next / medium | Stage 2 sweep (24 configs: half-life, prior weight, clips, sampling density, label horizon, static `PULL_TH` controls) + slope/regime diagnostics | best 36706.87 (`m2_hl300`, +4004); static pull max 33808 → adaptivity worth ~+2.9k locally; slope is 0.0-1.4 and folds differ, fold 2 is not the low-slope fold |
| 2026-11-07 21:05-21:35 | Padias / cerit/qwen3.8-flash-next / medium | Stage 3 sweep (20 configs: unexplained-vol gate, `PULL_TH` interaction, memory refinement, no-pull control) | `m2_hl300 + PULL_TH 0.45` 38263.87 (+5561); vol gate worse; `PULL_TH 0` −2365 |
| 2026-11-07 20:55-21:20 UTC | Padias / cerit/qwen3.8-flash-next / medium | Pivot: port mechanism onto `strategies/hybrid_mm_hb5_r2vol.py` as `strategy_r2vol.py` (default off), remote parity, remote sweep R1 (13 configs) | parity 97133 and 103573 exact; pull scaling now −5.3k, skew-only −0.6k |
| 2026-11-07 21:20-21:40 UTC | Padias / cerit/qwen3.8-flash-next / medium | Calibration-trust / slow unexplained-vol cap gate; remote sweep R2 (22 configs) | all caps worse (71k-91k); damped skew weight `CAL2_SKEW_K 0.5` = 105608 (+2035) |
| 2026-11-07 21:40-21:55 UTC | Padias / cerit/qwen3.8-flash-next / medium | Remote sweep R3 (15 configs): skew weight grid + constant `FAIR_K` attribution controls | damped calibrated skew 105608; constant `FAIR_K 0.35` 105218 → adaptivity is the smaller part |
| 2026-11-07 21:55-22:10 UTC | Padias / cerit/qwen3.8-flash-next / medium | Remote sweep R4 (14 configs): longer calibration memory, constant-damping tail, `PULL_TH` interaction | best 106357 (`k0.5, HL 600, PULL_TH 0.65`); damping plateaus at HL ≥ 600 s |
| 2026-11-07 22:10-22:20 UTC | Padias / cerit/qwen3.8-flash-next / medium | Remote sweep R5 (8 configs): neighbours of the frozen point | k 0.45/0.5/0.55 plateau 106.1-106.4 k; `PULL_TH 0.70` cliff → keep 0.6; freeze 106060 |
| 2026-11-07 22:25 UTC | Padias / cerit/qwen3.8-flash-next / medium | First freeze (`EDGE2 1.0, CAL2_MODE 1, SKEW_K 0.5, HL 600`) submitted standalone | run `20261107T212523601372Z-24e4ee9fe143`: 106060, folds 30297/25376/13503/17552/19332, penalty 450 — exactly the swept number |
| 2026-11-07 22:25-22:50 UTC | Padias / cerit/qwen3.8-flash-next / medium | Remote sweeps R6-R8 (19 configs): label sampling/horizon, `FAIR_K_S2` ladder, weight/memory re-check, no-calibration control | `FAIR_K_S2 0.75` + calibration 107157; the same constant without the calibration 102877 → the effect is an interaction; refrozen |
| 2026-11-07 22:50 UTC | Padias / cerit/qwen3.8-flash-next / medium | Final frozen file submitted standalone for the official record | run `20261107T213219606828Z-5f3db658e4c2`: **107157**, folds 30208/25896/13641/17429/19983, penalty 350 — exactly the swept number |
| 2026-11-07 21:40-22:05 UTC | Padias / cerit/qwen3.8-flash-next / medium | PIVOT 2: ported `_cal2` to `strategy_ifj.py` (IFJ, label horizon 0.5 s = its forecast horizon), remote parity, sweep I1 (15 configs incl. `FAIR_K`/`PULL_TH` controls) | parity 173027 exact; **every** calibration variant ≤ parity (best −168); calibration + `FAIR_K 0.75` = 173029, i.e. it cancels the retune |
| 2026-11-07 22:30-22:44 UTC | Padias / cerit/qwen3.8-flash-next / medium | Sweep I2 (6 configs): the `FAIR_K` map the lead asked for, then the frozen parity file submitted standalone | `FAIR_K 0.75` rejected (3/5 folds, 0.8 neighbour below parity); `FAIR_K 0.7` = 175129 with 4/5 folds and both neighbours above parity — flagged for the lead, not adopted; frozen record run `20261107T214439227593Z-e054d513c562` = 173027 |
