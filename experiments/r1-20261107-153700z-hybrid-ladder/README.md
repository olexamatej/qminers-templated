# r1-20261107-153700z-hybrid-ladder — HB3 plus next-level queue reservation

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
| ID / round | r1-20261107-153700z-hybrid-ladder / Round 1 |
| Member / model / reasoning effort | Padias (Matyas) / `claude-opus-5-5` / `high` |
| Branch | `experiments/r1-20261107-153700z-hybrid-ladder` |
| Created / updated | 2026-11-07 15:37 UTC / 2026-11-07 15:37 UTC |
| Parent and sources | [hybrid-mm](../r1-20261107-135000z-hybrid-mm/README.md) HB3 [`hybrid_mm_hb3.py`](../r1-20261107-135000z-hybrid-mm/hybrid_mm_hb3.py) (full-tape 5-fold CV 578 080, commit `684dbf8`). Related: alpha-mm-combos (ladder without forecast failed), sweep-fade (depth ≥3 sweeps rare). |
| Baseline | HB3 with identical code path: all new flags off reproduces `hybrid_mm_hb3.py`, scored with the parent's LOFO v3 coefficients (`research/cv/v3_coef_cv_f{k}.json`). |
| Experimental / promoted code | `strategy.py` on the branch / none |

## 1. Hypothesis

Written before any measurement: **If HB3 additionally keeps part of each side's quote capacity resting one tick behind the touch (a queue reservation), instead of placing it all at the target price and cancelling orders that fall off it, then full-tape 5-fold CV PnL rises by at least 1 % over HB3, because the parent showed the gain comes from joining the next level early; a standing reservation keeps that priority when the touch is consumed or the bid/ask improves, without giving up the touch when the forecast is favourable.**

- Target / horizon: no new prediction model; HB3's v3 1 s forecast unchanged (LOFO coefficients per fold).
- Change vs parent: execution only. `L2_FRAC` (share of side capacity reserved at touch−1 when the target is the touch), `L2_KEEP` (keep an existing order that sits one tick behind the target instead of cancelling it). Defaults off = HB3. Secondary, same mechanism family: forecast-conditioned touch size.
- Success criterion: 5-fold CV sum ≥ 1.01 × HB3 on this machine, wins ≥ 4/5 folds, penalty < 0.5 % of PnL. Otherwise reject.
- Data and access: [locked dataset](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). The whole public tape is already exposed for the hybrid family (parent phase 2), so this experiment follows the parent's full-tape CV protocol. No clean holdout exists; claims are limited to development evidence.
- Protocol: 5 × 40 min folds, cold start, book rebuilt from the prefix, competition settings (5 ms, depth 20, ±100, 1 000, 10 000/s), native engine. All tried configurations recorded in `research/ledger/`.

## 2. What works and how

Proposed, not yet verified: see hypothesis.

## 3. Results

not run
