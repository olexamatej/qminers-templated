# r2-20261107-223000z-bo-quoting — Bayesian optimisation of passive quoting on the IFJ stack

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
| ID / round | r2-20261107-223000z-bo-quoting / 2 |
| Team member / model / reasoning effort | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-223000z-bo-quoting` |
| Created | 2026-11-07 22:30 UTC |
| Parents | [ifj-stack](../r2-20261107-221000z-ifj-stack/README.md) (base file and its runs); [insert-fair-jump-mm](../r2-20261107-205200z-insert-fair-jump-mm/README.md) (845-configuration grid over IFJ constants on all five folds) |
| Baseline | [jk2-fk07-cf.py](../r2-20261107-221000z-ifj-stack/uploads/jk2-fk07-cf.py) SHA-256 `e565e9d8…38bd3`: remote walk-forward 179431 (33970 / 54490 / 42430 / 23804 / 24737; penalty 250; run `20261107T220727916844Z-7d4540870684`); folds 1–3 = 130890, folds 4–5 = 48541 |
| Experimental code | `experiments/r2-20261107-221000z-ifj-stack/uploads/jk2-fk07-cf.py` with class constants rewritten per trial; search space [space.json](space.json) |
| Decision | **archive** — best candidate passed a–c (180215, fwd 48878) but sits on a flat FAIR_K–EDGE1 ridge: its FAIR_K 0.9 neighbour equals the base (neighbourhood criterion d fails), and the team lead's central re-check showed the config does not improve the newer 181165 base (jk2-fk07-cf-rv.py) |

## 1. Hypothesis

The IFJ stack's constants in this group (FAIR_K, EDGE1, EDGE2, PULL_TH, MAX_DEPTH, INV_SKEW) were tuned one or two at a time, partly on IFJ before the jump-k2, FAIR_K and confidence changes, and on all five folds. **If** a multivariate Bayesian optimiser (Optuna TPE) searches them jointly on the stack, **then** it finds settings that improve the walk-forward over 179431, because interactions between these constants were not searched on this base.

- Overfitting control (fixed before measurement): the optimiser's objective is the sum of folds 1–3 only. Folds 4–5 are a forward check it never sees. A configuration counts as an improvement only if (a) its objective exceeds 130890, (b) its folds 4–5 sum is at least 48541 (the base's), (c) its 5-fold total exceeds 179431 with penalty ≤ 2250, and (d) single-step neighbours of every changed constant keep at least 60 % of its total gain.
- Budget: 150 optimiser trials plus ≤ 30 neighbourhood checks, all recorded with run_id. Remote runner, default expanding walk-forward, Round 2 train only, forecast coefficients fixed. Validation and test are not opened; no arena submission.
- Caveat: folds 4–5 were seen by earlier experiments when the base was built, so the forward check limits, but does not remove, selection bias.

## 2. Mechanism

No new mechanism: parameter search only. Bayesian optimisation (Optuna TPE via `qminers-remote-bo`) over six class constants of `jk2-fk07-cf.py` — [space.json](space.json): FAIR_K ∈ [0.4, 1.0] step 0.05, EDGE1 ∈ [0, 0.5] step 0.05, EDGE2 ∈ [0.2, 1.2] step 0.1, PULL_TH ∈ [0.3, 1.0] step 0.05, MAX_DEPTH ∈ {1, 2, 3}, INV_SKEW ∈ [0, 0.01] step 0.001. Objective = folds 1–3 only; folds 4–5 kept as forward check.

Trials run: **150 BO trials** (trial 0 = base, reproduces 130890 / 179431 exactly), 0 errors, 137 distinct parameter sets. Plus 11 neighbourhood single-step runs that had already completed when the team lead's stop instruction arrived; recorded for the record but the neighbourhood step was not used for selection per that instruction.

## 3. Results

Remote walk-forward, `qminers-remote-bo --trials 150 --parallel 4 --select-folds 1,2,3` (receipts [sweep/bo.jsonl](sweep/bo.jsonl), [sweep/neighbours_remote.jsonl](sweep/neighbours_remote.jsonl)).

### BO summary

- Best objective: **131401** (base 130890). Best 5-fold total: **180215** (base 179431).
- Of 150 trials, **23 beat the base on the objective**, of which **5 failed the forward check** (folds 4–5 < 48541) and 2 failed on total — overfitting evidence. 28 trials beat the base on forward, 22 on total.
- Among the 137 distinct parameter sets, 10 beat the objective; 7 of them passed criteria a–c (forward ≥ 48541, total > 179431, penalty ≤ 2250). All passing sets share FAIR_K 0.95 + EDGE1 0.05 with MAX_DEPTH 2, INV_SKEW 0; they spread over EDGE2 0.2–0.4 and PULL_TH 0.6–0.7 with totals 179883–180215, i.e. a flat plateau, and the top objective (131401, PULL_TH 0.55) actually *fails* forward.

Top candidates (one row per distinct parameter set, by objective):

| Trial | FAIR_K | EDGE1 | EDGE2 | PULL_TH | obj | fwd | total | a–c |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- |
| bo0075/bo0128/bo0144 | 0.95 | 0.05 | 0.5 / 0.3 | 0.55 | 131401 | 48515 | 179916 | fail (b) |
| bo0039/bo0050/bo0112/bo0139/bo0143 | 0.95 | 0.05 | 0.2 / 0.3 / 0.4 | 0.60 | 131337 | 48878 | 180215 | pass |
| bo0138 | 0.95 | 0.05 | 0.4 | 0.65 | 131312 | 48786 | 180098 | pass |
| bo0044 | 0.95 | 0.05 | 0.3 | 0.65 | 131112 | 48810 | 179922 | pass |
| bo0090/bo0106 | 0.95 | 0.05 | 0.2 / 0.3 | 0.70 | 131040 | 48843 | 179883 | pass |
| bo0093 | 0.90 | 0.05 | 0.2 | 0.55 | 130954 | 48134 | 179088 | fail (b)(c) |

### Neighbourhood (recorded before the stop instruction; not used for selection)

Single-step neighbours of the best candidate (FAIR_K 0.95, EDGE1 0.05, EDGE2 0.4, PULL_TH 0.6, gain over base 784; criterion d needs every neighbour ≥ 60 % of it):

| Neighbour | total | gain kept |
| --- | ---: | ---: |
| FAIR_K 0.9 | 179431 | 0 % |
| FAIR_K 1.0 | 176920 | −32 % |
| EDGE1 0.0 | 178574 | −109 % |
| EDGE1 0.1 | 175408 | −514 % |
| EDGE2 0.3 | 180215 | 100 % |
| EDGE2 0.5 | 180094 | 84 % |

Criterion (d) fails decisively: the gain survives only along the EDGE2 direction; one step in FAIR_K or EDGE1 loses all or most of it. Consistent with the lead's finding of a flat FAIR_K–EDGE1 ridge (181165-base probe totals 181165–181377, all within noise) that does not carry over.

### Criteria check

- (a) objective > 130890: **met** (131337).
- (b) forward ≥ 48541: **met** (48878).
- (c) total > 179431 with penalty ≤ 2250: **met** (180215, penalty 200; run `20261107T222134835556Z-d9ea25ac7e11`).
- (d) single-step neighbours keep ≥ 60 % of the gain: **not met** (FAIR_K 0.9 → 0 %, EDGE1 0.1 → negative).

**Decision: archive.** The ridge improvement is not robust on this base and does not carry over to the newer 181165 base. [best.json](best.json) records the archive decision.

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 22:30 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 22:18–22:31 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | BO 150 trials, objective folds 1–3 | 23 beat objective, 5 of them fail forward; best pass 180215; neighbourhood cliff on FAIR_K/EDGE1 |
| 2026-11-07 22:34–22:35 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | 11 neighbourhood runs (completed before stop instruction) | confirm ridge: FAIR_K 0.9 neighbour = base exactly |
| 2026-11-07 22:40 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Team lead stop: finding applied centrally, does not carry to 181165 base | decision archive |
