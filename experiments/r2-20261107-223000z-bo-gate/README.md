# r2-20261107-223000z-bo-gate — Bayesian optimisation of volatility gate and thin-book pull on the IFJ stack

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
| ID / round | r2-20261107-223000z-bo-gate / 2 |
| Team member / model / reasoning effort | Padias / cerit/qwen3.8-flash-next / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-223000z-bo-gate` |
| Created | 2026-11-07 22:30 UTC |
| Parents | [ifj-stack](../r2-20261107-221000z-ifj-stack/README.md) (base file and its runs); [insert-fair-jump-mm](../r2-20261107-205200z-insert-fair-jump-mm/README.md) (845-configuration grid over IFJ constants on all five folds) |
| Baseline | [jk2-fk07-cf.py](../r2-20261107-221000z-ifj-stack/uploads/jk2-fk07-cf.py) SHA-256 `e565e9d8…38bd3`: remote walk-forward 179431 (33970 / 54490 / 42430 / 23804 / 24737; penalty 250; run `20261107T220727916844Z-7d4540870684`); folds 1–3 = 130890, folds 4–5 = 48541 |
| Experimental code | `experiments/r2-20261107-221000z-ifj-stack/uploads/jk2-fk07-cf.py` with class constants rewritten per trial; search space [space.json](space.json) |
| Decision | **archive**: 33/150 trials beat the objective (folds 1–3) but none kept the base's forward (folds 4–5); no candidate reached the neighbourhood check |

## 1. Hypothesis

The IFJ stack's constants in this group (VG_TH, VG_WIN_US, VG_HOLD_US, VG_RED, THIN_D, THIN_MODE) were tuned one or two at a time, partly on IFJ before the jump-k2, FAIR_K and confidence changes, and on all five folds. **If** a multivariate Bayesian optimiser (Optuna TPE) searches them jointly on the stack, **then** it finds settings that improve the walk-forward over 179431, because interactions between these constants were not searched on this base.

- Overfitting control (fixed before measurement): the optimiser's objective is the sum of folds 1–3 only. Folds 4–5 are a forward check it never sees. A configuration counts as an improvement only if (a) its objective exceeds 130890, (b) its folds 4–5 sum is at least 48541 (the base's), (c) its 5-fold total exceeds 179431 with penalty ≤ 2250, and (d) single-step neighbours of every changed constant keep at least 60 % of its total gain.
- Budget: 150 optimiser trials plus ≤ 30 neighbourhood checks, all recorded with run_id. Remote runner, default expanding walk-forward, Round 2 train only, forecast coefficients fixed. Validation and test are not opened; no arena submission.
- Caveat: folds 4–5 were seen by earlier experiments when the base was built, so the forward check limits, but does not remove, selection bias.

## 2. Mechanism

No new mechanism: parameter search only. Remote Optuna-TPE Bayesian optimisation (`qminers-remote-bo`, 150 trials, parallel 4) of six class constants of `jk2-fk07-cf.py` per [space.json](space.json):

| Constant | Role in base | Search space |
| --- | --- | --- |
| VG_TH | trailing realized-vol level that gates passive quotes | 0.8–2.5, step 0.1 (base 1.5) |
| VG_WIN_US | vol window (µs) | 500 000–10 000 000, int, log (base 2 000 000) |
| VG_HOLD_US | gate hold after a trigger (µs) | 0–3 000 000, step 250 000 (base 0) |
| VG_RED | while gated keep reduce-only quotes instead of pulling all | {0, 1} (base 0) |
| THIN_D | pull quotes when visible side depth < THIN_D | {0, 50, 100, 200, 400} (base 0) |
| THIN_MODE | thin-book pull scope (1 side / both) | {1, 2} (base 2) |

Trials run: 150 of 150 budget (plus 0 neighbourhood checks — the step-2 pre-filter was empty, see below). Objective = folds 1–3 only, as registered. Trial 0 reproduced the base exactly (objective 130890 = 33970+54490+42430, forward 48541, total 179431), confirming identical evaluation conditions. Full log: [sweep/bo.jsonl](sweep/bo.jsonl).

## 3. Results

Remote walk-forward, one line per trial in [sweep/bo.jsonl](sweep/bo.jsonl).

**BO summary.** 150 trials; best objective 132107 (bo0095, +1217 over the base's 130890). **33 trials beat the objective** but **0 of the 33 also met the forward criterion** (folds 4–5 ≥ 48541) — every objective winner lost forward, the largest forward among them was 48251 (bo0144, −290 vs base). 3 trials beat the 5-fold total anyway (bo0095 179622, bo0149 179534, bo0142 179498, penalty 200), all driven by folds 1–3 with forward below base; all fail criterion (b). Max forward over all 150 trials was 49096 (bo0039, objective 127368 — far below base on folds 1–3), i.e. folds 1–3 and 4–5 pulled in opposite directions. All penalties ≤ 438 ≤ 2250, so (c)'s penalty clause never bound. The optimiser converged on VG_TH 1.9–2.2 with shorter VG_WIN_US (0.8–1.2 s) and VG_HOLD_US 1.0–1.5 s: a looser but longer gate helps folds 1–3 and consistently costs folds 4–5.

Top 10 by objective (base = bo0000 for reference):

| Trial | Objective (f1–3) | Forward (f4–5) | Total | Pen | Params |
| --- | ---: | ---: | ---: | ---: | --- |
| bo0000 (base) | 130890 | 48541 | 179431 | 250 | VG_TH=1.5 VG_WIN_US=2000000 VG_HOLD_US=0 VG_RED=0 THIN_D=0 THIN_MODE=2 |
| bo0095 | 132107 | 47515 | 179622 | 200 | VG_TH=1.9 VG_WIN_US=1174562 VG_HOLD_US=1000000 VG_RED=0 THIN_D=0 THIN_MODE=2 |
| bo0121 | 132047 | 43899 | 175946 | 200 | VG_TH=2.2 VG_WIN_US=973662 VG_HOLD_US=1500000 VG_RED=0 THIN_D=0 THIN_MODE=2 |
| bo0128 | 131875 | 46037 | 177912 | 250 | VG_TH=2.0 VG_WIN_US=848171 VG_HOLD_US=1250000 VG_RED=0 THIN_D=0 THIN_MODE=2 |
| bo0148 | 131859 | 44881 | 176740 | 250 | VG_TH=2.0 VG_WIN_US=792298 VG_HOLD_US=1250000 VG_RED=0 THIN_D=0 THIN_MODE=2 |
| bo0122 | 131695 | 43728 | 175423 | 200 | VG_TH=2.1 VG_WIN_US=1183411 VG_HOLD_US=1500000 VG_RED=0 THIN_D=0 THIN_MODE=2 |
| bo0142 | 131684 | 47814 | 179498 | 200 | VG_TH=1.9 VG_WIN_US=1110151 VG_HOLD_US=1000000 VG_RED=0 THIN_D=0 THIN_MODE=2 |
| bo0133 | 131579 | 45643 | 177222 | 250 | VG_TH=2.0 VG_WIN_US=864787 VG_HOLD_US=1250000 VG_RED=0 THIN_D=0 THIN_MODE=2 |
| bo0138 | 131498 | 46820 | 178318 | 250 | VG_TH=1.9 VG_WIN_US=1050922 VG_HOLD_US=1000000 VG_RED=0 THIN_D=0 THIN_MODE=2 |
| bo0149 | 131483 | 48051 | 179534 | 200 | VG_TH=2.0 VG_WIN_US=1041413 VG_HOLD_US=1250000 VG_RED=0 THIN_D=0 THIN_MODE=2 |
| bo0097 | 131426 | 46870 | 178296 | 200 | VG_TH=2.1 VG_WIN_US=1120144 VG_HOLD_US=1250000 VG_RED=0 THIN_D=200 THIN_MODE=1 |

(best run_ids in sweep/bo.jsonl; top totals: bo0095 `20261107T222520431730Z-9dfc4de07b22`, bo0149 `20261107T223007607302Z-f2cc87c4873e`, bo0142 `20261107T222928784386Z-4b5b683ff5a1`.)

**Neighbourhood check.** Not run: step 2 keeps only configurations with objective > 130890 **and** forward ≥ 48541 **and** penalty ≤ 2250, and zero of the 150 trials satisfied this pre-filter, so there was no candidate to probe. 0 of the ≤ 30 neighbourhood budget used.

### Decision: archive

Criteria checked one by one:
- (a) objective > 130890 — met by 33 trials (best 132107).
- (b) forward ≥ 48541 — **met by 0 of the 33**. Best forward among objective winners: 48251 (−290). Overfitting evidence: 33/33 (100 %) of objective winners lost forward.
- (c) total > 179431 with penalty ≤ 2250 — 3 trials exceeded total (penalties 200) but all had forward < 48541, so none combined with (b).
- (d) single-step neighbours keep ≥ 60 % of the total gain — not evaluated; no candidate survived (a)+(b).

Conclusion: on this base the volatility-gate/thin-book constants have no setting that improves folds 1–3 without giving it back on folds 4–5; the BO gains are fold-selection noise, not a mechanism improvement. Base `jk2-fk07-cf.py` unchanged; nothing promoted; no submission. [best.json](best.json) = `{"decision": "archive"}`.

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 22:30 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 22:31 | Padias / cerit/qwen3.8-flash-next / medium | 150-trial remote TPE BO on gate/thin constants, objective = folds 1–3 | base reproduced exactly; 33 trials beat objective, 0 of them met forward ≥ 48541; pre-filter empty, no neighbourhood check; archive |
