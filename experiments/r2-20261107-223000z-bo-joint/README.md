# r2-20261107-223000z-bo-joint — Bayesian optimisation of joint search over the most influential constants of all groups on the IFJ stack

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
| ID / round | r2-20261107-223000z-bo-joint / 2 |
| Team member / model / reasoning effort | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-223000z-bo-joint` |
| Created | 2026-11-07 22:30 UTC |
| Parents | [ifj-stack](../r2-20261107-221000z-ifj-stack/README.md) (base file and its runs); [insert-fair-jump-mm](../r2-20261107-205200z-insert-fair-jump-mm/README.md) (845-configuration grid over IFJ constants on all five folds) |
| Baseline | [jk2-fk07-cf.py](../r2-20261107-221000z-ifj-stack/uploads/jk2-fk07-cf.py) SHA-256 `e565e9d8…38bd3`: remote walk-forward 179431 (33970 / 54490 / 42430 / 23804 / 24737; penalty 250; run `20261107T220727916844Z-7d4540870684`); folds 1–3 = 130890, folds 4–5 = 48541 |
| Experimental code | `experiments/r2-20261107-221000z-ifj-stack/uploads/jk2-fk07-cf.py` with class constants rewritten per trial; search space [space.json](space.json) |
| Decision | **archive** — 117 of 220 trials beat the folds 1–3 objective but none passed the forward check or exceeded 179431; no candidate promoted, no submission |

## 1. Hypothesis

The IFJ stack's constants in this group (FAIR_K, EDGE1, EDGE2, PULL_TH, TAKE_TH, TAKE_TH_G, TAKE_SLIP_TH, VG_TH, CF_N, IMPJ_K) were tuned one or two at a time, partly on IFJ before the jump-k2, FAIR_K and confidence changes, and on all five folds. **If** a multivariate Bayesian optimiser (Optuna TPE) searches them jointly on the stack, **then** it finds settings that improve the walk-forward over 179431, because interactions between these constants were not searched on this base.

- Overfitting control (fixed before measurement): the optimiser's objective is the sum of folds 1–3 only. Folds 4–5 are a forward check it never sees. A configuration counts as an improvement only if (a) its objective exceeds 130890, (b) its folds 4–5 sum is at least 48541 (the base's), (c) its 5-fold total exceeds 179431 with penalty ≤ 2250, and (d) single-step neighbours of every changed constant keep at least 60 % of its total gain.
- Budget: 220 optimiser trials plus ≤ 30 neighbourhood checks, all recorded with run_id. Remote runner, default expanding walk-forward, Round 2 train only, forecast coefficients fixed. Validation and test are not opened; no arena submission.
- Caveat: folds 4–5 were seen by earlier experiments when the base was built, so the forward check limits, but does not remove, selection bias.

## 2. Mechanism

No new mechanism: parameter search only.

### 2a. Search space and trials run

[space.json](space.json) covers the 10 constants named in the hypothesis, jointly, in one Optuna TPE study (`qminers-remote-bo`, `--parallel 4 --select-folds 1,2,3`, remote runner, default expanding walk-forward, Round 2 train only, forecast coefficients fixed):

| Constant | Base | Range | Step |
| --- | ---: | --- | --- |
| FAIR_K | 0.7 | 0.5 – 0.9 | 0.05 |
| EDGE1 | 0.15 | 0.0 – 0.4 | 0.05 |
| EDGE2 | 0.5 | 0.3 – 1.0 | 0.1 |
| PULL_TH | 0.6 | 0.4 – 0.9 | 0.05 |
| TAKE_TH | 0.4 | 0.25 – 0.6 | 0.05 |
| TAKE_TH_G | 0.1 | −0.05 – 0.3 | 0.05 |
| TAKE_SLIP_TH | 1.5 | 1.0 – 2.5 | 0.25 |
| VG_TH | 1.5 | 1.1 – 2.0 | 0.1 |
| CF_N | 28 | 15 – 45 | int |
| IMPJ_K | 2 | 1 – 3 | int |

Trials run: **220 of 220 requested** (trial 0 is the base itself; it reproduced the registered baseline exactly — objective 130890, folds 33970 / 54490 / 42430 / 23804 / 24737, total 179431, penalty 250). All 220 finished with status `completed`, zero errors, zero timeouts; every trial is in [sweep/bo.jsonl](sweep/bo.jsonl) with its `run_id`. Neighbourhood checks (step 2) were **not** run: the team lead stopped the experiment once the fold-1–3 winner pool was empty, so no candidate reached that stage. Total remote cost: 220 evaluations, within the 220 + 30 budget.

## 3. Results

Hypothesis **not supported**. The optimiser improved the objective it sees but never improved the walk-forward it does not.

Counts over the 220 trials (base: objective 130890, forward 48541, total 179431):

| Criterion | Trials |
| --- | ---: |
| (a) objective (folds 1–3) > 130890 | **117** (105 distinct parameter sets; TPE revisits its optimum) |
| (b) forward (folds 4–5) ≥ 48541 among those 117 | **0** |
| (c) total > 179431 among those 117 | **0** |
| total > 179431 over all 220 trials, any criterion | **0** (max total observed = 179431, the base itself) |
| best objective reached | 134394 (+3504, +2.7 %) |
| best forward among objective-beaters | 47136 (−1405 vs base) |
| penalty ≤ 2250 among objective-beaters | 117 / 117 (max 380; the top cluster all carry 50, below the base's 250) |

Top 10 by objective, de-duplicated on the parameter vector (all rows share `IMPJ_K` 2 and `TAKE_SLIP_TH` 1.5; penalty 50 each):

| Objective | Forward | Total | FAIR_K / EDGE1 / EDGE2 / PULL_TH / TAKE_TH / TAKE_TH_G / TAKE_SLIP_TH / VG_TH / CF_N / IMPJ_K |
| ---: | ---: | ---: | --- |
| 134394 | 43627 | 178021 | 0.55 / 0.30 / 0.30 / 0.50 / 0.50 / 0.15 / 1.5 / 1.60 / 18 / 2 |
| 134394 | 43627 | 178021 | 0.55 / 0.30 / 0.50 / 0.50 / 0.50 / 0.15 / 1.5 / 1.60 / 18 / 2 |
| 134394 | 43627 | 178021 | 0.55 / 0.30 / 0.40 / 0.50 / 0.50 / 0.15 / 1.5 / 1.60 / 18 / 2 |
| 134369 | 43891 | 178260 | 0.55 / 0.30 / 0.30 / 0.55 / 0.50 / 0.15 / 1.5 / 1.60 / 19 / 2 |
| 134244 | 43627 | 177871 | 0.55 / 0.30 / 0.40 / 0.50 / 0.50 / 0.15 / 1.5 / 1.60 / 19 / 2 |
| 134232 | 43543 | 177775 | 0.55 / 0.30 / 0.40 / 0.45 / 0.50 / 0.15 / 1.5 / 1.60 / 18 / 2 |
| 134187 | 44141 | 178328 | 0.55 / 0.30 / 0.30 / 0.60 / 0.50 / 0.15 / 1.5 / 1.60 / 19 / 2 |
| 134115 | 44641 | 178756 | 0.55 / 0.30 / 0.30 / 0.55 / 0.50 / 0.15 / 1.5 / 1.50 / 19 / 2 |
| 134041 | 43891 | 177932 | 0.55 / 0.30 / 0.30 / 0.55 / 0.50 / 0.15 / 1.5 / 1.60 / 18 / 2 |
| 134041 | 43891 | 177932 | 0.55 / 0.30 / 0.40 / 0.55 / 0.50 / 0.15 / 1.5 / 1.60 / 18 / 2 |

Best single candidate's folds: 35511 / 54275 / 44608 / 21137 / 22490 — folds 1–3 up 3504 on the base, folds 4–5 down 4914. The gain is entirely inside the fitted window.

Direction the optimiser pushed (mean of the top 20 trials by objective vs base): FAIR_K 0.7 → 0.55 (down, i.e. less passive fair-value skew, to the edge of the range), EDGE1 0.15 → 0.30 (up), EDGE2 0.5 → 0.36 (down), PULL_TH 0.6 → 0.53 (down, fewer forecast pulls), TAKE_TH 0.4 → 0.50 (up, rarer/stronger takes), TAKE_TH_G 0.1 → 0.15 (up), VG_TH 1.5 → 1.6 (up, less gating), CF_N 28 → 18.4 (down, cheaper confidence saturation). Net story: a **more passive, slower, less gated** maker — thinner forecast conviction on the passive side, stricter takes, more time quoting. That profile earns folds 1–3 and gives it all back (and more) on folds 4–5, which is the shape the pre-registered control was designed to catch.

Neighbourhood checks: not run (stopped by the team lead at an empty winner pool; criterion (d) never reached).

### Criteria a–d, one by one

- **(a) objective (folds 1–3) > 130890** — met by 117 of 220 trials (best 134394). The optimiser did its job.
- **(b) forward (folds 4–5) ≥ 48541** — met by **none** of those 117. Best forward among objective-beaters 47136 (−1405). The winner pool is empty here, which is itself the finding: every fold-1–3 improvement was paid for by a fold-4–5 regression.
- **(c) 5-fold total > 179431 with penalty ≤ 2250** — met by **no trial at all**, including outside the objective pool. No trial beat the base's total.
- **(d) single-step neighbours keep ≥ 60 % of the total gain** — not evaluated: no candidate survived (a)–(c), so there was nothing to check and the lead stopped the run before step 2.

### Conclusion and decision

**Archive.** Joint Bayesian optimisation of these 10 constants on the IFJ stack found no setting that honestly beats 179431. The 117-vs-0 split between objective-beaters and forward-passers is the overfitting evidence this experiment was designed to produce: on this base the folds-1–3 surface is still tunable (+2.7 %) but the improvement is 100 % in-sample selection, consistent with the caveat registered in §1 that these constants — and these folds — had already been co-adapted by earlier grid and stacking work. No candidate is promoted, `strategies/` and `active.json` unchanged, no arena submission, validation and test not opened.

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 22:30 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 22:19–22:37 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | 220-trial joint TPE Bayesian optimisation over the 10 constants (folds 1–3 objective) | 117/220 beat the objective (best 134394), 0 pass the forward check, 0 beat total 179431; lead stopped before neighbourhood checks; archive |
