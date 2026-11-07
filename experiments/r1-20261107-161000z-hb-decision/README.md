# r1-20261107-161000z-hb-decision — Decision-targeted models for HB3's touch / step-back choice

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
| ID / round | r1-20261107-161000z-hb-decision / Round 1 |
| Member / model / reasoning effort | Padias / `claude-opus-5-5` / `high` |
| Branch | `experiments/r1-20261107-161000z-hb-decision` |
| Created / updated | 2026-11-07 16:10 UTC / 2026-11-07 17:15 UTC |
| Parent and sources | [hybrid-mm](../r1-20261107-135000z-hybrid-mm/README.md) HB3 [`hybrid_mm_hb3.py`](../r1-20261107-135000z-hybrid-mm/hybrid_mm_hb3.py) (5-fold CV 578 080). [hybrid-ladder](../r1-20261107-153700z-hybrid-ladder/README.md) (forecast R² +0.006 gave ≤ +0.2 % PnL; tools `cv.py`, `observe_rich.py`, `feat_search.py`). |
| Baseline | HB3: [strategy.py](strategy.py) with every new flag off is HB3; scored with the parent's LOFO v3 coefficients. Reproduced here: 578 080 (folds 110 881 · 116 187 · 119 722 · 118 002 · 113 288, penalty 200). |
| Experimental / promoted code | [strategy.py](strategy.py) (HB3 + flags, HB3-parity defaults) / none yet |

## 1. Hypothesis

Written before any measurement: **If HB3's per-side touch-versus-one-tick-back choice is additionally driven by a model trained on a decision-targeted label (the counterfactual value of a passive quote resting at the touch minus the value of the same quote one tick back, computed from the tape's FIFO order ids; or related labels such as the probability that the touch is traded through), used as an additive fair-value shift or as a gate on top of the 1 s mid forecast, then full-tape 5-fold CV PnL rises by at least 1 % over HB3 with at least 4/5 folds won, because the mid-forecast R² gains of hybrid-ladder came from states where the quote decision does not change, while the decision depends on queue-specific quantities (fill probability and fill markout at each level) that a mid regression only approximates.**

- Target / horizon: counterfactual marginal-order labels from the tape (fill at price P happens at the first market trade at P that consumes an order younger than our cutoff id, or any trade through P; markout = signed price minus mid h after the fill; unfilled within `T` = 0). Variants of `T`, `h` and side; plus weighted / asymmetric-loss refits of the 1 s forecast.
- Change vs parent: an extra per-side decision model and/or refitted forecast; quoting rule unchanged otherwise. All behind flags, defaults reproduce HB3.
- Success criterion: CV sum ≥ 1.01 × 578 080 = 583 861 and ≥ 4/5 folds won, penalty < 0.5 % of PnL. Otherwise reject that variant.
- Data and access: [locked dataset](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). The whole public tape is already exposed for the hybrid family; this follows the parent's full-tape CV protocol. No clean holdout exists; claims are development evidence only.
- Protocol: 5 × 40 min folds, cold start, book rebuilt from the prefix, competition settings (5 ms, depth 20, ±100, 1 000, 10 000/s), native engine. Every learned coefficient is fitted leave-one-fold-out with a 60 s purge (beyond the label horizon). Scalar policy weights (K's, thresholds) are tuned on the CV sum, as in the parent. Every configuration is recorded in [research/ledger/](research/ledger/).

## 2. What works and how

Proposed, not yet verified.

## 3. Results

not run

### Interim attempts

| UTC / run / commit | Member / model / effort | What we tried | Result / lesson |
| --- | --- | --- | --- |
| 17:12 / cv | Padias / claude-opus-5-5 / high | HB3 reproduction with this experiment's `cv.py` | 578 080 exact |
