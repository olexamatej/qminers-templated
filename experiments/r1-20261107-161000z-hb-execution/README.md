# r1-20261107-161000z-hb-execution — HB3 execution, queue position and inventory dynamics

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
| ID / round | r1-20261107-161000z-hb-execution / Round 1 |
| Member / model / reasoning effort | Padias / `claude-opus-5-5` / `high` |
| Branch | `experiments/r1-20261107-161000z-hb-execution` |
| Created / updated | 2026-11-07 16:10 UTC / 2026-11-07 17:05 UTC |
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

- Code: [strategy.py](strategy.py) = HB3 plus flags; defaults reproduce HB3 exactly (CV 578 080, same folds).
  - `IMP2`: at spread ≥ 2, improve inside the spread only if `floor(fair_b − IMP2)` (resp. `ceil(fair_s + IMP2)`) clears the touch; otherwise the EDGE2 rule, capped at the touch. Decouples the *improve* threshold from the *stay at the touch vs step back* threshold, which HB3 ties together through one `EDGE2`.
  - `EDGE_PIN`: spread-1 reducing-side edge while |inv| ≥ 100.
  - `TAKE_FREE` (reduce-only take sized by inventory, ignores resting; fill guard trims after) and `FLIP_CAP` (cap the reducing side at |inv| + cap): implemented, **not run**.
- Tools: [research/diag.py](research/diag.py) wraps the strategy callbacks (no behaviour change, PnL identical) and records every callback's market touch/inventory and every fill with order kind, inventory before, forecast, ahead, order age; [research/analyze.py](research/analyze.py) prints per-lot markout tables (0/0.1/1/5/30/120 s) by kind, reducing/increasing, |inv|, fill size, forecast-in-favour, spread, age. [research/cv.py](research/cv.py) = hybrid-ladder CV tool pointed at this strategy, compares against stored HB3 folds.

### Where HB3 earns (folds f0, f2, f4; 1.33 M lots, 22 471 fills; markout at 120 s ≈ PnL)

- Edge vs pre-fill mid 0.54–0.55 /lot, 1 s markout 0.25 /lot: adverse selection eats ~0.3 /lot within 1 s. Every fill class is positive at 1 s except fills with the forecast against us (≈ 33 % of volume at ~0 /lot; −0.12 /lot for pfav in (−0.5, −0.2]).
- By order kind (1 s markout /lot): touch 0.245 (79 % of volume), stepped back 0.276 (9.5 %), improved inside spread 0.418 (12 %), unwind −0.94 (negligible).
- Reducing fills 82 % of volume at 0.285 /lot; increasing fills 17 % at 0.189 /lot.
- Fill size: ≤ 50 lots 0.39–0.45 /lot; 150–200 lots (level sweeps through our flip order) 0.175 /lot, 32 % of volume.
- Inventory: |inv| = 100 for 47 % of the time, 1–50 for 27 %, 51–90 for 22 %; ~1 470 ±100 flips per 40 min, median transit 0.26 s. Fills occur almost always with 0 market lots ahead in the last snapshot. Crossing (taker) fills from latency are negligible (≈ 0.03 % of volume).

## 3. Results

5-fold full-tape CV, native engine, LOFO v3 coefficients, baseline HB3 578 080 (110 881 · 116 187 · 119 722 · 118 002 · 113 288). Ledger: [research/ledger/cv.jsonl](research/ledger/cv.jsonl) (24 configs).

| Config | CV sum | Δ vs HB3 | Folds won |
| --- | ---: | ---: | ---: |
| HB3 parity (defaults) | 578 080 | 0 | — |
| `EDGE2` 0.2 / 0.35 / 0.65 / 0.8 (coupled) | 516 637 / 561 662 / 563 414 / 522 233 | −10.6 / −2.8 / −2.5 / −9.7 % | 0/5 each |
| `IMP2` 0.3 / 0.4 / 0.6 / 0.7 (EDGE2 0.5) | 546 087 / 565 299 / 576 079 / 576 326 | −5.5 / −2.2 / −0.35 / −0.30 % | 0–1/5 |
| `IMP2=0.5`, `EDGE2` 0.7 / 0.6 | 554 865 / 570 762 | −4.0 / −1.3 % | 0/5 |
| `IMP2=0.5`, `EDGE2` 0.4 / 0.3 / 0.2 | 580 529 / 581 516 / 582 105 | +0.42 / +0.59 / +0.70 % | 5/5 |
| **`IMP2=0.5`, `EDGE2=0.1`** | **582 559** | **+0.77 %** | **5/5** |
| `IMP2=0.5`, `EDGE2=−0.1` | 582 635 | +0.79 % | 5/5 |
| `IMP2=0.6`, `EDGE2` 0.2 / 0.1 / −0.1 | 580 196 / 580 822 / 580 794 | +0.37 / +0.47 / +0.47 % | 4/5 |
| `IMP2=0.5 EDGE2=0.1`, `EDGE_PIN` −0.1 / 0.0 / 0.2 / 0.3 | 568 265 / 575 327 / 560 937 / 517 918 | −1.7 / −0.5 / −3.0 / −10.4 % | 0–2/5 |

Penalty stays 150–200 for the winners (< 0.05 %).

### Conclusion and decision

- **Supported, but below the pre-registered bar.** Splitting HB3's single spread-2 threshold into "improve only if the forecast tilt ≥ 0.5" and "otherwise stay at the touch unless tilt < −0.9" (`IMP2=0.5`, `EDGE2≈0.1`) wins 5/5 folds at +0.77 %, flat for `EDGE2` in [−0.1, 0.2]. The criterion was +1 % with ≥ 4/5 folds, so this is a consistent small gain, not a qualifying result. Mechanism (interpretation): at spread ≥ 2 the touch is the next price to trade; stepping behind it gives up the fill without the join-the-next-level-early benefit of spread 1. Improving inside the spread is only worth it with strong forecast support (lower `IMP2` loses up to −5.5 %).
- **Rejected:** coupled `EDGE2` changes (peak at 0.5 is sharp only because it ties two thresholds); pinned-inventory reducing edge `EDGE_PIN` (HB3's 0.1 is optimal; more aggressive or more cautious at ±100 both lose).
- Decision: `pending` — the `IMP2=0.5, EDGE2=0.1` change is a candidate add-on to stack with other teams' improvements; not frozen as a standalone file (work stopped on coordinator request before ≥ +1 % was reached).
- Not run (stopped): `TAKE_FREE` reduce-only exits at ±100, `FLIP_CAP` partial flips, cancel-race fill diagnostics (fills on orders with a cancel in flight), queue-priority keep on touch move-away with an ahead threshold.

### Interim attempts

| UTC / run / commit | Member / model / effort | What we tried | Result / lesson |
| --- | --- | --- | --- |
| 16:20 / cv / `b696cb5` | Padias / claude-opus-5-5 / high | HB3 parity; fill markout diagnostics f0/f2/f4; EDGE2 grid; IMP2/EDGE2 split | parity 578 080; split +0.77 % 5/5 |
| 17:00 / cv | same | EDGE_PIN grid on top of the split | all ≤ −0.5 %; stopped on coordinator request |
