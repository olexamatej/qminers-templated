# r1-20261107-161000z-hb-execution — HB3 execution, queue position and inventory dynamics

| Field | Value |
| --- | --- |
| ID / round | r1-20261107-161000z-hb-execution / Round 1 |
| Member / model / reasoning effort | Padias / `claude-opus-5-5` / `high` |
| Branch | `experiments/r1-20261107-161000z-hb-execution` |
| Created / updated | 2026-11-07 16:10 UTC / 2026-11-07 16:10 UTC |
| Parent and sources | [hybrid-mm](../r1-20261107-135000z-hybrid-mm/README.md) HB3 [`hybrid_mm_hb3.py`](../r1-20261107-135000z-hybrid-mm/hybrid_mm_hb3.py) (5-fold CV 578 080). Related: [hybrid-ladder](../r1-20261107-153700z-hybrid-ladder/README.md) (reservations/oversize rejected; CV tool). |
| Baseline | HB3 with identical code path: `strategy.py` with all new flags at their defaults reproduces `hybrid_mm_hb3.py`, scored with the parent's LOFO v3 coefficients. |
| Experimental / promoted code | [strategy.py](strategy.py) / none |

## 1. Hypothesis

Written before any measurement: **If HB3's execution layer (order placement, cancellation, sizing of the reducing vs increasing side, reaction to new price levels, exits when pinned at ±100) is changed so that it keeps queue priority where it is worth keeping and spends the ±100 capacity where fills mark out best, then full-tape 5-fold CV PnL rises by at least 1 % over HB3 with ≥ 4/5 folds won, because HB3's PnL is bound by capacity at the target price and by queue position, and its current execution rules (cancel-on-price-change, one 200-lot flip order, joining at the back of the queue) were never optimized against per-fill markouts.**

- Target / horizon: no new prediction model; HB3's v3 1 s forecast (LOFO coefficients per fold).
- Change vs parent: execution only, every mechanism behind a flag whose default reproduces HB3.
- Success criterion: CV sum ≥ 1.01 × 578 080 = 583 861, wins ≥ 4/5 folds, penalty < 0.5 % of PnL. Otherwise reject that variant.
- Data and access: [locked dataset](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). The whole public tape is already exposed for the hybrid family; no clean holdout. Claims are development evidence only.
- Protocol: 5 × 40 min folds, cold start, book rebuilt from the prefix, competition settings (5 ms, depth 20, ±100, 1 000, 10 000/s), native engine; [research/cv.py](research/cv.py); every configuration recorded in [research/ledger/cv.jsonl](research/ledger/cv.jsonl). Tuning on CV sums overfits; small gains (< 0.5 %) are treated as noise.

## 2. What works and how

Proposed, not yet verified: first instrument where PnL is made and lost (per-fill markout by touch vs stepped-back, reducing vs increasing side, inventory level, fill size, spread), then target the losing fill classes.

## 3. Results

not run

### Interim attempts

| UTC / run / commit | Member / model / effort | What we tried | Result / lesson |
| --- | --- | --- | --- |
