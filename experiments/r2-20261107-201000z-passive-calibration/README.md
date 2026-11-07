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
| Decision | pending |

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

<!--TABLE_LOCAL-->

Local reading: with stale (Round 1) weights the realized/predicted slope is well below 1, so `pred_eff` mainly **relaxes**
the forecast pull. That is worth +4.0k aggregate (`m2_hl300`), beats the best *static* pull threshold (+1.1k at
`PULL_TH 0.9`) and the no-pull control (−2.4k), so on that baseline the adaptivity is real. `CAL2_MODE 1` (skew only) is
worth about nothing, and the unexplained-vol gate flips the losing fold positive but destroys the winning folds.

### Post-pivot remote evidence (team baseline `hybrid_mm_hb5_r2vol.py`, per-fold forecast refit, target 103573)

Parity first: `r1_parity` = **97133** and `r1_e2` (`EDGE2 = 1.0`) = **103573**, both exactly the team's recorded numbers,
and `r2_parity2` reproduced 97133 again after the gate code was added. Every remote row below is a runner job
(`run_id` in `sweep/remote_r*.jsonl`), attribution Padias / cerit/qwen3.8-flash-next / medium.

<!--TABLE_REMOTE-->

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
  **105608** (+2035 over 103573), i.e. letting the online slope pull the quote skew *toward* the unadjusted mid rather
  than scaling it at full weight.
- Pending attribution: constant `FAIR_K` controls decide whether that +2k is the online slope or just a smaller skew
  weight (see the R3 table).

### Decision

<!--DECISION-->

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:10 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 20:15-20:35 | Padias / cerit/qwen3.8-flash-next / medium | Setup (native build, dataset cache, 32702.87 parity), `_cal2` estimator, stage 1 variants (mode × half-life, 10 configs) | pull-only scaling best: 36557.87 (+3855); skew-only ≈ baseline |
| 2026-11-07 20:35-21:05 | Padias / cerit/qwen3.8-flash-next / medium | Stage 2 sweep (24 configs: half-life, prior weight, clips, sampling density, label horizon, static `PULL_TH` controls) + slope/regime diagnostics | best 36706.87 (`m2_hl300`, +4004); static pull max 33808 → adaptivity worth ~+2.9k locally; slope is 0.0-1.4 and folds differ, fold 2 is not the low-slope fold |
| 2026-11-07 21:05-21:35 | Padias / cerit/qwen3.8-flash-next / medium | Stage 3 sweep (20 configs: unexplained-vol gate, `PULL_TH` interaction, memory refinement, no-pull control) | `m2_hl300 + PULL_TH 0.45` 38263.87 (+5561); vol gate worse; `PULL_TH 0` −2365 |
| 2026-11-07 20:55-21:20 UTC | Padias / cerit/qwen3.8-flash-next / medium | Pivot: port mechanism onto `strategies/hybrid_mm_hb5_r2vol.py` as `strategy_r2vol.py` (default off), remote parity, remote sweep R1 (13 configs) | parity 97133 and 103573 exact; pull scaling now −5.3k, skew-only −0.6k |
| 2026-11-07 21:20-21:40 UTC | Padias / cerit/qwen3.8-flash-next / medium | Calibration-trust / slow unexplained-vol cap gate; remote sweep R2 (22 configs) | all caps worse (71k-91k); damped skew weight `CAL2_SKEW_K 0.5` = 105608 (+2035) |
| 2026-11-07 21:40- UTC | Padias / cerit/qwen3.8-flash-next / medium | Remote sweep R3 (15 configs): skew weight grid + constant `FAIR_K` attribution controls | see R3 table |
