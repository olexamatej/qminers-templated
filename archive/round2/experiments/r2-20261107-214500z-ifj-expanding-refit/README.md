# Expanding per-fold refit of the insert-fair forecast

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
| ID / round | r2-20261107-214500z-ifj-expanding-refit / 2 |
| Team member / model / reasoning effort | Padi142 / claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-214500z-ifj-expanding-refit` |
| Created | 2026-11-07 21:33 UTC (the ID timestamp is nominal) |
| Parent | LufyCZ's [insert-fair jump MM](../r2-20261107-205200z-insert-fair-jump-mm/README.md) (`origin/experiments/r2-20261107-205200z-insert-fair-jump-mm` at `12ac1e59`); the policy is `ifj-best` from [calm take-profit](../r2-20261107-213000z-ifj-calm-take-profit/README.md) (parent + `TAKE_SLIP_TH 1.5`, runner WF 173027) |
| Baseline | the same policy with the literal [0, 1350) s coefficients in every fold, i.e. the runner's `fixed` resolution and the Round 2 submission's coefficients |

## 1. Hypothesis (before measurement)

**If** the insert-fair forecast is refit for each walk-forward fold on that fold's full expanding prefix, rather than frozen at the first 1350 s, **then** walk-forward PnL improves, **because** later folds then use up to 2.3× more data and more recent market behaviour, on the same features and label. This decides whether the final submission should be refit on more data. The parent and its submission used [0, 1350) s only.

- Fit recipe (parent `tools/fit.py`, unchanged): record-only replay (QUOTE 0, TAKE_TH 0, SNIPE 0) on train `[0, 3600) s` only, rows every 50 ms; label `mid(t + 0.5 s) − mid(t)`; OLS with intercept over all 15 features. Fold k uses rows with `t ≥ 60 s` and `t + 0.5 s < start_k`, so labels are purged at the fold boundary.
- Recipe check: the fold-1 refit must reproduce the parent's literal coefficients.
- Evaluation: the default plan (5 expanding folds, initial fraction 0.375, train `[67, 3600000000)` µs, scored `[1350000041, 3600000000)`). Each fold is a cold-start account with the market prefix rebuilt, run **locally** because the remote runner has no fit adapter for these features. The local Python reference engine is used (no C compiler here); it reproduced the runner's parent folds exactly (171682 and 173027 fold by fold). Fold 1 is identical to the baseline by construction.
- Success criterion: aggregate ≥ baseline + 1000 with ≥3/4 paired wins on folds 2–5 (fold 1 is a tie by construction) and no penalty increase > 500. Otherwise the frozen fit stands.
- Data: Round 2 `88ff641e…f9f4`; nothing beyond 3600 s is recorded or replayed. No validation/test, no submission.

## 2. Mechanism

No policy change: same file, with only `COEF`/`INTERCEPT` replaced per fold. A secondary diagnostic is the out-of-sample forecast correlation per fold for the frozen and the refit coefficients.

## 3. Results

**Decision: archive; keep the frozen [0, 1350) s fit.** Evidence: [refit_wf.py](refit_wf.py) → [results.json](results.json), with per-fold coefficients, fit row counts, OOS correlation and the exact SHA-256 of every evaluated file. Local Python reference engine, standard CLI risk settings; total runtime 163 s.

| Fold | Fixed (literal [0, 1350) s) | Expanding refit | Δ | Fit rows | OOS corr fixed → refit |
| --- | ---: | ---: | ---: | ---: | --- |
| 1 | 31808 | 32814 | +1006 | 24314 | 0.133 → 0.118 |
| 2 | 52505 | 48089 | −4416 | 32796 | 0.329 → 0.293 |
| 3 | 40641 | 28567 | −12074 | 41288 | 0.184 → 0.220 |
| 4 | 23242 | 17179 | −6063 | 49784 | 0.155 → 0.144 |
| 5 | 24831 | 22446 | −2385 | 58271 | 0.169 → 0.144 |
| **Total** | **173027** | **149095** | **−23932** | | |

- The fixed baseline reproduces the remote runner's `ifj-best` folds exactly. Refit loses all 4 informative folds; the criterion fails.
- Recipe check is **not exact**: the fold-1 refit has 24314 rows against the parent's 24318, and the max |coefficient difference| from the literals is 0.049. The likely cause is 50 ms recording-grid alignment (the parent recorded the full tape from t = 0; this replay ends at 3600 s). Fold 1 is therefore not an exact tie (+1006). The 2–5 conclusion does not depend on it.
- Observed: more training data lowered OOS forecast correlation in 3/4 later folds. Hypothesis (not verified): the feature–label relation drifts, and [0, 1350) s happens to transfer well on this tape.
- Implication for submissions: the parent's [0, 1350) s coefficients are the better-supported choice on this evidence. Naively refitting on all public data is **not** supported. This is one public tape; private behaviour is unknown.

No validation/test replay, no promotion, no submission. Possible next questions (unregistered): a rolling refit of the last 1350 s, or shrinkage toward the early fit.

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:33 / registration | Padi142 / claude-opus-5-5 / high | Register expanding-refit protocol and criterion | not run |
| 2026-11-07 21:34–21:37 / run | Padi142 / claude-opus-5-5 / high | Train-only record, five prefix fits, 10 local fold replays | fixed 173027 vs refit 149095 (−23932, 0/4 wins); archive |
