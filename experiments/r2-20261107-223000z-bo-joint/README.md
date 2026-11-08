# r2-20261107-223000z-bo-joint — Bayesian optimisation of joint search over the most influential constants of all groups on the IFJ stack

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
| ID / round | r2-20261107-223000z-bo-joint / 2 |
| Team member / model / reasoning effort | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-223000z-bo-joint` |
| Created | 2026-11-07 22:30 UTC |
| Parents | [ifj-stack](../r2-20261107-221000z-ifj-stack/README.md) (base file and its runs); [insert-fair-jump-mm](../r2-20261107-205200z-insert-fair-jump-mm/README.md) (845-configuration grid over IFJ constants on all five folds) |
| Baseline | [jk2-fk07-cf.py](../r2-20261107-221000z-ifj-stack/uploads/jk2-fk07-cf.py) SHA-256 `e565e9d8…38bd3`: remote walk-forward 179431 (33970 / 54490 / 42430 / 23804 / 24737; penalty 250; run `20261107T220727916844Z-7d4540870684`); folds 1–3 = 130890, folds 4–5 = 48541 |
| Experimental code | `experiments/r2-20261107-221000z-ifj-stack/uploads/jk2-fk07-cf.py` with class constants rewritten per trial; search space [space.json](space.json) |
| Decision | pending |

## 1. Hypothesis

The IFJ stack's constants in this group (FAIR_K, EDGE1, EDGE2, PULL_TH, TAKE_TH, TAKE_TH_G, TAKE_SLIP_TH, VG_TH, CF_N, IMPJ_K) were tuned one or two at a time, partly on IFJ before the jump-k2, FAIR_K and confidence changes, and on all five folds. **If** a multivariate Bayesian optimiser (Optuna TPE) searches them jointly on the stack, **then** it finds settings that improve the walk-forward over 179431, because interactions between these constants were not searched on this base.

- Overfitting control (fixed before measurement): the optimiser's objective is the sum of folds 1–3 only. Folds 4–5 are a forward check it never sees. A configuration counts as an improvement only if (a) its objective exceeds 130890, (b) its folds 4–5 sum is at least 48541 (the base's), (c) its 5-fold total exceeds 179431 with penalty ≤ 2250, and (d) single-step neighbours of every changed constant keep at least 60 % of its total gain.
- Budget: 220 optimiser trials plus ≤ 30 neighbourhood checks, all recorded with run_id. Remote runner, default expanding walk-forward, Round 2 train only, forecast coefficients fixed. Validation and test are not opened; no arena submission.
- Caveat: folds 4–5 were seen by earlier experiments when the base was built, so the forward check limits, but does not remove, selection bias.

## 2. Mechanism

No new mechanism: parameter search only.

## 3. Results

not run

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 22:30 | Padias / claude-opus-5-5 / high | Registration | not run |
