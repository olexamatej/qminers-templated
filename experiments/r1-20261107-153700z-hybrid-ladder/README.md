# r1-20261107-153700z-hybrid-ladder — HB3 plus next-level queue reservation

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
| ID / round | r1-20261107-153700z-hybrid-ladder / Round 1 |
| Member / model / reasoning effort | Padias (Matyas) / `claude-opus-5-5` / `high` |
| Branch | `experiments/r1-20261107-153700z-hybrid-ladder` |
| Created / updated | 2026-11-07 15:37 UTC / 2026-11-07 16:05 UTC |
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

- Code: [strategy.py](strategy.py) = HB3 plus flags, all off by default (default config reproduces HB3 CV 578 080 exactly on this machine).
  - `L2_FRAC`, `L2_BACK_FRAC`, `L2_KEEP`, `L2_MIN`: queue reservation one tick behind the target (`_side_ladder`).
  - `QUOTE_EXTRA`: quote/guard capacity beyond `MAX_POS`.
  - v4 forecast: if `len(COEF) > 28` the strategy appends `ageimb` (log qty-weighted touch order age, bid minus ask; age = newest market order id minus order id), `dep` (touch queue / its peak since the price became the touch, bid minus ask), `lnb` (log1p order-count gap), `ni3c` (ni³). The full-book id scan runs only when the `ageimb` coefficient is non-zero (it roughly quadruples runtime).
- Tools (reusable): [research/cv.py](research/cv.py) runs 5-fold full-tape CV sweeps with LOFO coefficients (`--coef v3|v4*`) and appends to [research/ledger/cv.jsonl](research/ledger/cv.jsonl). [research/observe_rich.py](research/observe_rich.py) records a no-trade full-tape tape with L1–L5 depth, order counts, front/max order, order-age stats and trade counts (2 min, 4.4 M rows → `logs/hladder/tape_rich.npz`, gitignored). [research/feat_search.py](research/feat_search.py) gives LOFO R² of base + candidate features. [research/fit_v4.py](research/fit_v4.py) writes per-fold coefficients to [research/cv/](research/cv/).
- Strategy-vs-tape feature parity was checked exactly (max abs diff ≤ 1e-16 for all 32 features on the first 200 s).

## 3. Results

All 5-fold full-tape CV sums, native engine, this machine; baseline HB3 578 080 (folds 110 881 · 116 187 · 119 722 · 118 002 · 113 288, penalty 200). Full ledger: [research/ledger/cv.jsonl](research/ledger/cv.jsonl).

| Config | CV sum | vs HB3 | Folds won |
| --- | ---: | ---: | ---: |
| `L2_BACK_FRAC=0.3` | 565 554 | −2.2 % | 0/5 |
| `L2_FRAC` 0.2–0.5 (± keep / back) | 454 808 – 509 214 | −12 … −21 % | 0/5 |
| `L2_KEEP` only | 447 988 | −22.5 % | 0/5 |
| `QUOTE_EXTRA` 10 / 25 / 50 / 100 | −85 055 … −580 908 | | 0/5 (pnl + penalty also below HB3) |
| v4 all four, K 0.45 / K3 0.3 | 575 715 | −0.41 % | 2/5 |
| v4 `dep+lnb+ni3c`, K 0.45 | **579 331** | +0.22 % | 3/5 |
| v4 `ageimb`, K 0.45 | 575 945 | −0.37 % | |
| v4 `dep`, K 0.45 | 574 749 | −0.58 % | |

Forecast LOFO R² (mean of 5 folds): v3 base 0.1695; + `ageimb` 0.1738; + `dep` 0.1720; + `ageimb+dep+lnb+ni3c` 0.1755 (gain on 5/5 folds).

### Conclusion and decision

- **Rejected.** Every reservation variant loses: volume falls from 2.22 M to 1.2–1.4 M lots because capacity parked off the target is capacity missing at the price that earns. Oversizing is worse even before penalty: the extra lots fill only on sweeps that go through the level.
- **Forecast R² has decoupled from PnL.** +0.006 R² (≈ +3.5 % by the parent's earlier elasticity) gives at most +0.2 % PnL, within noise. The added R² comes from states where the quote decision does not change, or the no-trade book differs on-policy (our fills absorb aggressive volume that drives depletion and age).
- Decision: `archive`. Reuse the tools above. Next questions: a decision-targeted model (fill toxicity at the touch rather than mid R²), and inventory/flip dynamics (inventory sits at ±100 for most of the time: q50 ≈ 92–96).

### Interim attempts

| UTC / run / commit | Member / model / effort | What we tried | Result / lesson |
| --- | --- | --- | --- |
| 15:45 / cv / `cbe7cf2` | Padias / claude-opus-5-5 / high | HB3 reproduction; ladder grid; QUOTE_EXTRA | 578 080 exact; all ladder/oversize variants negative |
| 16:50 / cv / `1a64944` | same | rich observer, feature search, v4 refits, CV | R² +0.006, PnL ≤ +0.22 % |
