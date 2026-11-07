# r1-20261107-161000z-hb-decision — Decision-targeted models for HB3's touch / step-back choice

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r1-20261107-161000z-hb-decision / Round 1 |
| Member / model / reasoning effort | Padias / `claude-opus-5-5` / `high` |
| Branch | `experiments/r1-20261107-161000z-hb-decision` |
| Created / updated | 2026-11-07 16:10 UTC / 2026-11-07 17:50 UTC |
| Parent and sources | [hybrid-mm](../r1-20261107-135000z-hybrid-mm/README.md) HB3 [`hybrid_mm_hb3.py`](../r1-20261107-135000z-hybrid-mm/hybrid_mm_hb3.py) (5-fold CV 578 080). [hybrid-ladder](../r1-20261107-153700z-hybrid-ladder/README.md) (forecast R² +0.006 gave ≤ +0.2 % PnL; tools `cv.py`, `observe_rich.py`, `feat_search.py`). |
| Baseline | HB3: [strategy.py](strategy.py) with every new flag off is HB3; scored with the parent's LOFO v3 coefficients. Reproduced here: 578 080 (folds 110 881 · 116 187 · 119 722 · 118 002 · 113 288, penalty 200). |
| Experimental / promoted code | [strategy.py](strategy.py) (HB3 + `DEC_*` flags, HB3-parity defaults) / none |

## 1. Hypothesis

Written before any measurement: **If HB3's per-side touch-versus-one-tick-back choice is additionally driven by a model trained on a decision-targeted label (the counterfactual value of a passive quote resting at the touch minus the value of the same quote one tick back, computed from the tape's FIFO order ids; or related labels such as the probability that the touch is traded through), used as an additive fair-value shift or as a gate on top of the 1 s mid forecast, then full-tape 5-fold CV PnL rises by at least 1 % over HB3 with at least 4/5 folds won, because the mid-forecast R² gains of hybrid-ladder came from states where the quote decision does not change, while the decision depends on queue-specific quantities (fill probability and fill markout at each level) that a mid regression only approximates.**

- Target / horizon: counterfactual marginal-order labels from the tape (fill at price P happens at the first market trade at P that consumes an order younger than our cutoff id, or any trade through P; markout = signed price minus mid h after the fill; unfilled within `T` = 0). Variants of `T`, `h` and side; plus weighted / asymmetric-loss refits of the 1 s forecast.
- Change vs parent: an extra per-side decision model and/or refitted forecast; quoting rule unchanged otherwise. All behind flags, defaults reproduce HB3.
- Success criterion: CV sum ≥ 1.01 × 578 080 = 583 861 and ≥ 4/5 folds won, penalty < 0.5 % of PnL. Otherwise reject that variant.
- Data and access: [locked dataset](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). The whole public tape is already exposed for the hybrid family; this follows the parent's full-tape CV protocol. No clean holdout exists; claims are development evidence only.
- Protocol: 5 × 40 min folds, cold start, book rebuilt from the prefix, competition settings (5 ms, depth 20, ±100, 1 000, 10 000/s), native engine. Every learned coefficient is fitted leave-one-fold-out with a 60 s purge (beyond the label horizon). Scalar policy weights (K's, thresholds) are tuned on the CV sum, as in the parent. Every configuration is recorded in [research/ledger/](research/ledger/).

## 2. What works and how

Verified after measurement. The experiment stopped early when the coordinator asked for a wind-down.

- **Code.** [strategy.py](strategy.py) is HB3 plus a per-side decision model `db/da = INT + COEF · (x[28], pred, pred³)` at spread 1. `DEC_MODE` selects how it is used:
  - 1: the model alone decides touch vs one tick back (deeper HB3 targets are kept).
  - 2: additive fair shift, `fb += DEC_K·db` and `fs -= DEC_K·da`.
  - 3: extra step-backs only.
  - 4: promotions only.

  Thresholds are `DEC_TH_INC/RED`. With the defaults (off) it reproduces HB3 exactly (578 080).
- **Counterfactual FIFO fill label (reusable).**
  - [research/observe_trades.py](research/observe_trades.py) records every market trade with its maker order id (15 s, `logs/hdecision/trades.npz`).
  - [research/cf_label.py](research/cf_label.py) computes, for every callback and both sides, when a marginal 1-lot order would fill if it landed at t+5 ms at the touch, 1 tick back or 2 ticks back. Order ids increase with insertion time. The order therefore fills on the first trade on its book side that either trades through P or trades at P against a maker younger than the cutoff id. A lexicographic key, a range-max sparse table and binary lifting answer the 26 M queries in about 20 s.
  - [research/cf_values.py](research/cf_values.py) turns the delays into values. The value is the markout h after the fill if the order fills within T and before the touch moves away, and 0 otherwise.
  - [research/dec_fit.py](research/dec_fit.py) fits leave-one-fold-out per-side linear models of `D = V(touch) − V(back) − λ·Δoccupancy` and scores rules offline.
  - [research/dec_data.py](research/dec_data.py) caches the aligned feature and label arrays.
- **Measured counterfactual facts** (spread 1, both sides pooled, bucketed by pred on the buy side):
  - A fresh marginal order fills within 1 s / 5 s 62 % / 87 % of the time at the touch and 22 % / 60 % one tick back.
  - Without an opportunity cost (λ = 0), the back quote beats the touch for every pred below about +0.3. In other words, the static label says "almost always step back".
  - With λ = 0.3–0.5 per lot-second (roughly what HB3 earns per resting lot), the crossover moves to pred ≈ −0.4…−0.6. That is close to HB3's tuned boundary (about −0.7).
  - Offline decision score (sum of D where the rule quotes the touch; λ 0.4, T 2 s): HB3 rule 0.182, best single s-threshold 0.190, LOFO model 0.217.
- **Likely reason it fails in the simulator (a proposed explanation, not proven).** The label models a *fresh* order at the back of the queue. HB3's touch orders are mostly *old*: they were placed one tick back and became the touch with queue priority (the join-early mechanism). The real decision is whether to keep a prioritized order or move it, and keeping it is worth much more than a fresh order. The static label therefore recommends stepping back far too often: the model quotes the touch 71 % of the time against HB3's 85 %, and volume collapses from 2.22 M to 1.5 M lots. Even the part orthogonal to pred (`--orth`) hurts as an additive term. Its extra information therefore reflects the wrong policy, not missing signal.
- **Weighted and robust refits of the 1 s forecast** ([research/fit_weighted.py](research/fit_weighted.py); LOFO; R² only, **not traded**). Mean OOS R², all rows / band rows |p| ∈ (0.4, 1):

  | Fit | All rows | Band rows |
  | --- | ---: | ---: |
  | v3 | 0.1695 | 0.3317 |
  | Spread-1 rows only | 0.1681 | 0.3298 |
  | Band weight at \|p\| 0.7 | 0.1677 | **0.3334** |
  | Band weight at \|p\| 0.5 | 0.1692 | 0.3313 |
  | Label clipped at 1.5 | 0.1671 | 0.3252 |
  | Huber 1.0 | 0.1695 | 0.3318 |

  Near-threshold R² moves by at most +0.002, so none seemed worth a CV run before the stop. The coefficient files are in `research/cv/w_*` for a later run.

## 3. Results

5-fold full-tape CV on the native engine, with LOFO coefficients for every learned model. Baseline: HB3 578 080 (folds 110 881 · 116 187 · 119 722 · 118 002 · 113 288, penalty 200). Ledger: [research/ledger/cv.jsonl](research/ledger/cv.jsonl). Label `dl04` uses λ 0.4, T 2 s and h 1 s. `dl04o` is the same label with the part explained by (1, pred, pred³) removed.

| Config | CV sum | Δ vs HB3 | Folds won | Penalty | Volume |
| --- | ---: | ---: | ---: | ---: | ---: |
| HB3 (repro) | 578 080 | — | — | 200 | 2 221 507 |
| `dl04o` additive `DEC_K` 0.3 | 563 912 | −2.5 % | 0/5 | 335 | 2 304 724 |
| `dl04` additive `DEC_K` 0.5 | 557 649 | −3.5 % | 0/5 | 277 | 2 353 740 |
| `dl04o` additive `DEC_K` 0.6 | 556 828 | −3.7 % | 0/5 | 250 | 2 359 666 |
| `dl04` additive `DEC_K` 1.0 | 549 317 | −5.0 % | 0/5 | 250 | 2 405 530 |
| `dl04` step-back gate (mode 3), th 0 | 448 690 | −22.4 % | 0/5 | 200 | 1 547 935 |
| `dl04` step-back gate, th_inc 0.05 | 430 952 | −25.5 % | 0/5 | 470 | 1 490 059 |
| `dl04` full replacement (mode 1), th 0 | 360 025 | −37.7 % | 0/5 | 585 | 1 854 333 |
| `dl04` full replacement, th_inc 0.05 | 347 214 | −39.9 % | 0/5 | 470 | 1 781 455 |

### Conclusion and decision

- **Rejected** for the static counterfactual label: every variant loses on all five folds. As a gate it repeats lufy's fill-model failure (−22 … −40 %). As an additive term it costs 2.5–5 %.
- Lesson: a decision label for HB3 must reflect the queue position HB3's own orders actually have (on-policy). Keeping an existing, prioritized touch order is worth something different from placing a fresh one, and the join-early gain lives exactly in that difference.
- Decision: `archive`. The weighted and robust forecast refits have not been tested in trading (R² near the threshold ≤ +0.002).
- Open ideas:
  1. On-policy keep-vs-move label: record the cutoff ids of HB3's own orders per callback and evaluate `V(keep existing order) − V(move fresh)` with the same FIFO rule (`cf_label.first_above` already supports any cutoff).
  2. CV the `w_band7` / `w_hub1` refits with a small K/K3 re-tune.
  3. Calibrate λ so that the offline crossover matches HB3's tuned boundary, then use the label only to re-rank features, not to set the threshold.

### Interim attempts

| UTC / run / commit | Member / model / effort | What we tried | Result / lesson |
| --- | --- | --- | --- |
| 17:12 / cv | Padias / claude-opus-5-5 / high | HB3 reproduction with this experiment's `cv.py` | 578 080 exact |
| 17:30 / cv / `2980058` | same | FIFO counterfactual label; per-side LOFO decision model as gate, replacement or additive term | All 0/5 folds, −2.5 … −40 % |
| 17:45 / fit only | same | Weighted, spread-1-only, clipped and Huber refits of the 1 s forecast | R² ≤ +0.002 near the threshold; not traded (wind-down) |
