# r1-20261107-161000z-hb-online — HB3 with an online-adaptive forecast, plus overlay ideas

| Field | Value |
| --- | --- |
| ID / round | r1-20261107-161000z-hb-online / Round 1 |
| Member / model / reasoning effort | Padias / `claude-opus-5-5` / `high` |
| Branch | `experiments/r1-20261107-161000z-hb-online` |
| Created / updated | 2026-11-07 16:10 UTC / 2026-11-07 17:20 UTC |
| Parent and sources | [hybrid-mm](../r1-20261107-135000z-hybrid-mm/README.md) HB3 [`hybrid_mm_hb3.py`](../r1-20261107-135000z-hybrid-mm/hybrid_mm_hb3.py) (5-fold CV 578 080). Tools from [hybrid-ladder](../r1-20261107-153700z-hybrid-ladder/README.md) (`cv.py`, `feat_search.py`, `tape_rich.npz`). |
| Baseline | HB3 with identical code path: [strategy.py](strategy.py) with all new flags off, LOFO v3 coefficients per fold. Reproduced 578 080 exactly (folds 110 881 · 116 187 · 119 722 · 118 002 · 113 288, penalty 200). |
| Experimental / promoted code | [strategy.py](strategy.py) / none yet |

## 1. Hypothesis

Written before any backtest of the new mechanisms.

**If HB3's fixed 1 s forecast coefficients are updated online and causally (recursive ridge regression towards a prior, exponential forgetting, labels used only once the 1 s outcome is known), then (a) starting from the LOFO coefficients the 5-fold CV PnL rises by ≥ 1 % with ≥ 4/5 folds won, because the coefficients track regime drift within the tape; and (b) starting from a zero prior the strategy keeps ≥ 90 % of HB3's CV PnL, which would make the forecast robust to a private tape whose coefficients differ.**

- Target / horizon: unchanged; market-only mid at t + 5 ms + 1 s minus mid at t + 5 ms.
- Change vs parent: forecast coefficients only (flag `ONL`, plus `ONL_HL_S`, `ONL_LAM`, `ONL_PRIOR_ZERO`); quoting rule unchanged. Further ideas (separate flags, each written down before measurement in section 3) are measured against the same baseline.
- Success criterion: CV sum ≥ 1.01 × 578 080 with ≥ 4/5 folds won and penalty < 0.5 % of PnL; for (b), ≥ 0.9 × 578 080.
- Data and access: [locked dataset](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). The whole public tape is already exposed for the hybrid family, so this follows the parent's full-tape 5-fold CV protocol (5 × 40 min, cold start, book rebuilt from the prefix, competition settings, native engine). No clean holdout; claims are development evidence only.
- Protocol: online state starts empty at each fold start (cold start), so (b) is a pessimistic test of learning speed. Priors are the parent's LOFO coefficients for the scored fold.

## 2. What works and how

To be filled after measurement.

## 3. Results

Not run yet.

### Interim attempts

| UTC / run / commit | Member / model / effort | What we tried | Result / lesson |
| --- | --- | --- | --- |
| 17:12 / cv / — | Padias / claude-opus-5-5 / high | HB3 reproduction | 578 080 exact |
