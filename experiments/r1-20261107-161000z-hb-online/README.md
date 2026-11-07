# r1-20261107-161000z-hb-online — HB3 with an online-adaptive forecast, plus overlay ideas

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
| ID / round | r1-20261107-161000z-hb-online / Round 1 |
| Member / model / reasoning effort | Padias / `claude-opus-5-5` / `high` |
| Branch | `experiments/r1-20261107-161000z-hb-online` |
| Created / updated | 2026-11-07 16:10 UTC / 2026-11-07 18:05 UTC |
| Parent and sources | [hybrid-mm](../r1-20261107-135000z-hybrid-mm/README.md) HB3 [`hybrid_mm_hb3.py`](../r1-20261107-135000z-hybrid-mm/hybrid_mm_hb3.py) (5-fold CV 578 080). Tools from [hybrid-ladder](../r1-20261107-153700z-hybrid-ladder/README.md) (`cv.py`, `feat_search.py`, `tape_rich.npz`). |
| Baseline | HB3 with identical code path: [strategy.py](strategy.py) with all new flags off, LOFO v3 coefficients per fold. Reproduced 578 080 exactly (folds 110 881 · 116 187 · 119 722 · 118 002 · 113 288, penalty 200). |
| Experimental / promoted code | [strategy.py](strategy.py) (all flags, HB3-parity defaults) / none (archived) |

## 1. Hypothesis

Written before any backtest of the new mechanisms.

**If HB3's fixed 1 s forecast coefficients are updated online and causally (recursive ridge regression towards a prior, exponential forgetting, labels used only once the 1 s outcome is known), then (a) starting from the LOFO coefficients the 5-fold CV PnL rises by ≥ 1 % with ≥ 4/5 folds won, because the coefficients track regime drift within the tape; and (b) starting from a zero prior the strategy keeps ≥ 90 % of HB3's CV PnL, which would make the forecast robust to a private tape whose coefficients differ.**

- Target / horizon: unchanged; market-only mid at t + 5 ms + 1 s minus mid at t + 5 ms.
- Change vs parent: forecast coefficients only (flag `ONL`, plus `ONL_HL_S`, `ONL_LAM`, `ONL_PRIOR_ZERO`); quoting rule unchanged. Further ideas (separate flags, each written down before measurement in section 3) are measured against the same baseline.
- Success criterion: CV sum ≥ 1.01 × 578 080 with ≥ 4/5 folds won and penalty < 0.5 % of PnL; for (b), ≥ 0.9 × 578 080.
- Data and access: [locked dataset](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). The whole public tape is already exposed for the hybrid family, so this follows the parent's full-tape 5-fold CV protocol (5 × 40 min, cold start, book rebuilt from the prefix, competition settings, native engine). No clean holdout; claims are development evidence only.
- Protocol: online state starts empty at each fold start (cold start), so (b) is a pessimistic test of learning speed. Priors are the parent's LOFO coefficients for the scored fold.

## 2. What works and how

- Code: [strategy.py](strategy.py) = HB3 plus flags, all off by default (default reproduces HB3 CV 578 080 exactly).
  - `ONL`, `ONL_LAM`, `ONL_HL_S`, `ONL_PRIOR_ZERO`, `ONL_INT_LAM`, `ONL_SUB`, `ONL_BATCH_US`, `ONL_MIN_W`: online ridge forecast (`_online`). Every 3rd callback stores the feature row. Every 10 s, rows whose label (market mid at t+5 ms+1 s minus mid at t+5 ms, from the strategy's own mid-change log) is already known are added to the decayed X'X / X'y. The solve is ridge towards the prior (class COEF or zero), with per-feature scaling so `ONL_LAM` is in equivalent samples. Uses numpy; one 29×29 solve per 10 s; full-tape runtime 88 s vs 82 s for HB3.
  - `QA_EXIST_ONLY` (with `QAWARE`): queue-aware step-back only for our resting orders.
  - `VOL_ALPHA`, `VOL_REF`: scale pred by (mid changes/s over 60 s ÷ ref)^alpha, clipped to [0.5, 2].
  - `SIDE_MAX`: cap total resting quantity per side. **Implemented, not measured.**
- Research tools: [research/cv.py](research/cv.py) (copy of hybrid-ladder's, plus `--strategy`, workers 3), [research/batch.sh](research/batch.sh), [research/full.py](research/full.py) (continuous full-tape runs), [research/online_offline.py](research/online_offline.py) (offline causal simulation of the online learner on `tape_rich.npz`), [research/diag.py](research/diag.py) + [research/analyze_fills.py](research/analyze_fills.py) (per-fill markouts by queue position / forecast / inventory), [research/sweep_stats.py](research/sweep_stats.py), [research/flow_state.py](research/flow_state.py). Ledgers: [research/ledger/cv.jsonl](research/ledger/cv.jsonl), [research/ledger/full.jsonl](research/ledger/full.jsonl).

### Measured market and fill facts (no-trade tape, HB3 LOFO diagnostics)

- **Aggressive flow looks like Poisson arrivals that do not depend on the book.** Each side gets about 4 aggressive events/s in every touch-imbalance bucket (3.85–4.01/s). Large trades do not cluster: P(sell ≥ 200 lots within 200 ms) is 0.136 after a large sell and 0.139 otherwise; the same holds for ≥ 500 lots and for 50 ms or 1 s windows. Sizes: median 60, p90 343, p99 1 208 lots. **A Hawkes/self-exciting sweep predictor has nothing to work with on this tape.** The predictability comes from the limit-order and cancel book mechanics, which the linear forecast already captures.
- HB3 per fill, all folds (2.22 M lots): edge vs mid at the fill 0.436/lot. Markout is 0.268/lot at 1 s and stays flat to 60 s (0.263), so adverse selection is entirely within about 1 s and longer-horizon direction signals cannot add much. Mid-to-mid holding PnL is about −66 k per fold.
- By queue position at the fill (touch, spread 1): ahead 0 → +0.316/lot (741 k lots); 1–100 → +0.258; 100–300 → +0.031; 300–700 → −0.162; ≥ 700 → −0.5. Deep fills are toxic because only large aggressors reach them. Even so, leaving deep orders loses (below): the queue position's future value outweighs the sweep risk.
- By forecast at the fill: touch fills with side·pred in [−0.6, −0.2) lose −0.14/lot (249 k lots). Fills one tick behind (`kind −1`) and inside the spread (`kind +1`, mk1 +0.43, mk60 +0.60) are positive in almost every bucket.
- |inventory| ≥ 90 for 52 % of the time and ≥ 100 for 47 %. 83 % of filled lots reduce |inventory|.

## 3. Results

5-fold full-tape CV with LOFO v3 coefficients, native engine, competition settings. HB3 = 578 080 (110 881 · 116 187 · 119 722 · 118 002 · 113 288, penalty 200). Folds won = folds above HB3's same fold.

| Config | CV sum | Δ vs HB3 | Folds won | Penalty |
| --- | ---: | ---: | ---: | ---: |
| HB3 (reproduction) | 578 080 | 0 | — | 200 |
| `ONL` prior LOFO, `ONL_LAM`=300 000, intercept anchored (`ONL_INT_LAM`=1) | 571 608 | −1.12 % | 0/5 | 350 |
| `ONL` prior LOFO, `ONL_LAM`=30 000, intercept anchored | 564 698 | −2.31 % | 0/5 | 250 |
| `ONL` prior LOFO, `ONL_LAM`=30 000 | 564 126 | −2.41 % | 0/5 | 300 |
| `ONL` prior LOFO, `ONL_LAM`=3 000 | 558 750 | −3.34 % | 1/5 | 261 |
| `ONL` zero prior, `ONL_LAM`=3 000 | 557 314 | −3.59 % | 0/5 | 554 |
| `ONL` zero prior, `ONL_LAM`=300, no forgetting | 549 642 | −4.92 % | 0/5 | 261 |
| `ONL` zero prior, `ONL_LAM`=300, half-life 1 200 s | 549 694 | −4.91 % | 0/5 | 200 |
| `VOL_ALPHA`=+0.5 | 574 412 | −0.63 % | 0/5 | 150 |
| `VOL_ALPHA`=−0.5 | 573 979 | −0.71 % | 1/5 | 150 |
| `EDGE2`=0.65 | 563 414 | −2.54 % | 0/5 | 203 |
| `EDGE2`=0.35 | 561 662 | −2.84 % | 0/5 | 431 |
| `QAWARE`+`QA_EXIST_ONLY`, `QA_PRED_TH`=−0.2, `AHEAD_TH`=400 | 543 164 | −6.04 % | 0/5 | 588 |
| same, `AHEAD_TH`=150 | 514 239 | −11.04 % | 0/5 | 1 128 |
| `QA_PRED_TH`=0, `AHEAD_TH`=400 | 488 592 | −15.48 % | 0/5 | 976 |
| `QA_PRED_TH`=0, `AHEAD_TH`=150 | 417 767 | −27.73 % | 0/5 | 2 053 |

Offline check of the online learner (forecast R², mean of 5 folds; [research/online_offline.py](research/online_offline.py)): fixed LOFO 0.1695. Prior LOFO: λ=30 000 gives 0.163, λ=3 000 gives 0.154, λ=300 gives 0.138; forgetting does not help. Zero prior: λ=300 gives 0.135 (fold cold start). A 2-parameter online calibration (intercept + scale) gives 0.164–0.167. Every adaptation loses R². The coefficients are stable across the tape, so online fitting only adds estimation noise.

**Full tape, one continuous 3.3 h run (the private tape's length)** ([research/ledger/full.jsonl](research/ledger/full.jsonl)). HB3 uses the all-data v3 coefficients here, i.e. **in-sample**.

| Config | Full-tape PnL | Δ | 20-min blocks |
| --- | ---: | ---: | --- |
| HB3 (in-sample coefficients) | 576 872 | — | 55 114 · 55 395 · 58 794 · 57 243 · 60 310 · 58 919 · 57 570 · 60 458 · 56 309 · 56 760 |
| `ONL` **zero prior**, λ=3 000 | 573 829 | −0.53 % | 52 056 · 56 404 · 58 947 · 56 657 · 59 802 · 58 149 · 58 037 · 61 453 · 56 286 · 56 038 |
| `ONL` zero prior, λ=300 | 572 569 | −0.75 % | 50 134 · 55 716 · 58 946 · … |

The forecast here is learned from nothing, using only data the strategy has already seen. It loses about 3 k in the first 20-min block (warm-up) and then matches the in-sample HB3 block for block (6/10 blocks ≥ HB3 for λ=3 000). Runtime is 88 s on 1 CPU.

### Conclusion and decision

- **(a) Rejected.** An online refit starting from the LOFO coefficients never helps. The loss shrinks as the prior strengthens (−1.1 % at λ=300 k), so the coefficients do not drift within the public tape, and refitting only adds noise.
- **(b) Supported, and stronger than required.** A zero-prior online forecast keeps 95 % of HB3 in 40-min cold-start folds and 99.5 % over the 3.3 h tape, even though HB3 is in-sample there. **This is the main reusable result: a private-round strategy does not need the public coefficients to be right.** `ONL=True` with the public coefficients as the prior (λ ≈ 300 k, ≈ −1 % on this tape) or a zero prior (≈ −0.5 % over 3.3 h) is cheap insurance if the private tape's book dynamics differ. Whether to pay that premium is a team decision; it cannot be tested on this tape.
- Activity-scaled forecast, `EDGE2` retuning and queue-aware leave rules all lose. Leaving deep resting orders is strongly negative even though deep fills are toxic: queue priority is worth more than the sweep risk.
- No configuration reached +1 %. **Decision: `archive`.** No `hb_online_best.py` was frozen. HB3 remains the best strategy.
- Open ideas: (1) measure `SIDE_MAX` (100/150: limits the fill size from a single sweep; q ≥ 150 fills earn only 0.18/lot at 1 s vs 0.39 for 10–50-lot fills). (2) A structural queue-reactive model that uses the Poisson, state-independent market-order flow and its size distribution to value the stay/leave/join-early choice directly. (3) Run the online forecast on the next round's data before committing to fixed coefficients.

### Interim attempts

| UTC / run / commit | Member / model / effort | What we tried | Result / lesson |
| --- | --- | --- | --- |
| 17:12 / cv / `757a3cb` | Padias / claude-opus-5-5 / high | HB3 reproduction; offline online-learner R² simulation | 578 080 exact; every online variant loses R² |
| 17:25 / cv / `a8d955e` | same | `ONL` LOFO/zero prior; fill diagnostics; `QA_EXIST_ONLY` | −1.1 … −4.9 %; −6 … −28 % |
| 17:50 / cv + full / — | same | intercept anchoring, `VOL_ALPHA`, `EDGE2`, zero prior on full tape; flow/sweep statistics | all CV < HB3; zero prior full tape −0.5 % vs in-sample HB3; Poisson flow |
