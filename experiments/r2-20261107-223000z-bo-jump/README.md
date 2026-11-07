# r2-20261107-223000z-bo-jump — Bayesian optimisation of jump-onset (IMPJ) takes on the IFJ stack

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
| ID / round | r2-20261107-223000z-bo-jump / 2 |
| Team member / model / reasoning effort | Padias / cerit/qwen3.8-flash-next / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-223000z-bo-jump` |
| Created | 2026-11-07 22:30 UTC |
| Parents | [ifj-stack](../r2-20261107-221000z-ifj-stack/README.md) (base file and its runs); [insert-fair-jump-mm](../r2-20261107-205200z-insert-fair-jump-mm/README.md) (845-configuration grid over IFJ constants on all five folds) |
| Baseline | [jk2-fk07-cf.py](../r2-20261107-221000z-ifj-stack/uploads/jk2-fk07-cf.py) SHA-256 `e565e9d8…38bd3`: remote walk-forward 179431 (33970 / 54490 / 42430 / 23804 / 24737; penalty 250; run `20261107T220727916844Z-7d4540870684`); folds 1–3 = 130890, folds 4–5 = 48541 |
| Experimental code | `experiments/r2-20261107-221000z-ifj-stack/uploads/jk2-fk07-cf.py` with class constants rewritten per trial; search space [space.json](space.json) |
| Decision | **archive** — no setting passes the pre-registered criteria a–d; base 179431 stands |

## 1. Hypothesis

The IFJ stack's constants in this group (IMPJ_K, IMPJ_GAP, IMPJ_MAXD, IMPJ_SLIP, IMPJ_COOL_US) were tuned one or two at a time, partly on IFJ before the jump-k2, FAIR_K and confidence changes, and on all five folds. **If** a multivariate Bayesian optimiser (Optuna TPE) searches them jointly on the stack, **then** it finds settings that improve the walk-forward over 179431, because interactions between these constants were not searched on this base.

- Overfitting control (fixed before measurement): the optimiser's objective is the sum of folds 1–3 only. Folds 4–5 are a forward check it never sees. A configuration counts as an improvement only if (a) its objective exceeds 130890, (b) its folds 4–5 sum is at least 48541 (the base's), (c) its 5-fold total exceeds 179431 with penalty ≤ 2250, and (d) single-step neighbours of every changed constant keep at least 60 % of its total gain.
- Budget: 120 optimiser trials plus ≤ 30 neighbourhood checks, all recorded with run_id. Remote runner, default expanding walk-forward, Round 2 train only, forecast coefficients fixed. Validation and test are not opened; no arena submission.
- Caveat: folds 4–5 were seen by earlier experiments when the base was built, so the forward check limits, but does not remove, selection bias.

## 2. Mechanism

No new mechanism: parameter search only.

Search space ([space.json](space.json)), 5 constants jointly, 120 Optuna multivariate-TPE trials (`--parallel 4`, seed default), objective = folds 1+2+3 only:

| Constant | Range | Base |
| --- | --- | ---: |
| `IMPJ_K` | int 1–4 | 2 |
| `IMPJ_GAP` | int 0–3 | 1 |
| `IMPJ_MAXD` | {250, 500, 1000, 2000, 5000} | 1000 |
| `IMPJ_SLIP` | int 0–3 | 0 |
| `IMPJ_COOL_US` | int log 20 000–500 000 | 100 000 |

Trials run: 120 BO (all completed, 0 errors; trial 0 reproduced the base exactly at 130890 / 48541 / 179431) plus 6 single-step neighbourhood checks on the one surviving candidate = 126 remote runs. Records: [sweep/bo.jsonl](sweep/bo.jsonl), [sweep/neighbours_remote.jsonl](sweep/neighbours_remote.jsonl).

## 3. Results

Remote runner, default expanding walk-forward on Round 2 train, receipts in the two sweep files above. Best objective over 120 trials: **131175** (base 130890).

| Filter | Trials |
| --- | ---: |
| Beat the base on the objective (folds 1–3 > 130890) | 27 |
| of those, **fail** the forward check (folds 4–5 < 48541) | **26** |
| of those, pass the forward check | 1 |
| Beat the base on total (> 179431) | 25 |
| Pass a+b+c (objective, forward ≥ 48541, penalty ≤ 2250) | 1 |

26 of 27 objective wins lose on the forward folds — the optimiser's gains are selection on folds 1–3. Only 3 of 120 trials have forward > 48541 at all (all `IMPJ_MAXD` 500, totals 176455/178031), and none of those is above the base on the objective.

### Top 10 by total (identical rows grouped; the 5-fold total is highly degenerate in `IMPJ_COOL_US`)

| Objective | Forward | Total | Penalty | K | GAP | MAXD | SLIP | `IMPJ_COOL_US` (trials) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 131175 | 48360 | 179535 | 250 | 2 | 2 | 1000 | 0 | 68569–118697 (18) |
| 131125 | 48360 | 179485 | 250 | 2 | 2 | 1000 | 0 | 46568–63198 (6) |
| 130920 | 48541 | **179461** | 250 | 2 | 1 | 1000 | 0 | 122456 (1) |
| 130890 | 48541 | 179431 | 250 | 2 | 1 | 1000 | 0 | 26743–101729 (8, = base) |
| 130971 | 48360 | 179331 | 250 | 2 | 2 | 1000 | 0 | 37926–41677 (2) |
| 130845 | 48360 | 179205 | 250 | 2 | 2 | 1000 | 0 | 23525 (1) |
| 130712 | 48445 | 179157 | 250 | 3 | 1 | 1000 | 1 | 29402–49607 (2) |
| 130445 | 48465 | 178910 | 250 | 3 | 2 | 1000 | 1 | 69349–97146 (2) |
| 130222 | 48360 | 178582 | 250 | 2 | 2 | 2000 | 0 | 69780–82696 (2) |
| 130103 | 48268 | 178371 | 250 | 2 | 1 | 1000 | 1 | 44889–67636 (2) |

The two highest-objective settings are the same change: `IMPJ_GAP` 1 → 2 (accept a jump insert two ticks from the stale touch). It buys +235…+285 on folds 1–3 and −181 on folds 4–5, so the total gain (+54…+104) is inside the forward loss and the configuration is not eligible. Everything else the optimiser tried is below the base. Best total per constant value: `IMPJ_K` 2 (179535) ≫ 3 (179157) > 4 (178207) > 1 (176564); `IMPJ_MAXD` 1000 best, 250/5000 much worse; `IMPJ_SLIP` 0 strictly best. The base sits at the top of every one-dimensional marginal; the multivariate search found no interaction worth having.

### Candidate and neighbourhood (criterion d)

One candidate survived a–c: `IMPJ_K 2, IMPJ_GAP 1, IMPJ_MAXD 1000, IMPJ_SLIP 0, IMPJ_COOL_US 122456` (run `20261107T221843525266Z-9e3b674be9a3`), total 179461, gain **+30**, entirely one extra fill in fold 2 (54520 vs 54490); folds 1, 3, 4, 5 have exactly the base PnL. `IMPJ_COOL_US` was the only constant that differed, so the single-step neighbours are ±10 % on the log scale:

| `IMPJ_COOL_US` | Total | Gain vs 179431 | Retained | Run |
| --- | ---: | ---: | ---: | --- |
| 97965 (−20 %) | 179431 | 0 | 0 % | `20261107T223020354283Z-e83d12f4a1e3` |
| **110210 (−10 %, required)** | 179431 | 0 | **0 %** | `20261107T223020353704Z-cd5aeecbe9c4` |
| 116333 (−5 %) | 179431 | 0 | 0 % | `20261107T223020334012Z-21414203c17a` |
| 122456 (candidate) | 179461 | +30 | — | `20261107T221843525266Z-9e3b674be9a3` |
| 128579 (+5 %) | 179461 | +30 | 100 % | `20261107T223020369845Z-5406ec44c94f` |
| **134702 (+10 %, required)** | 179461 | +30 | 100 % | `20261107T223041663003Z-36492ef7b34b` |
| 153070 (+25 %) | 177949 | −1482 | −4940 % | `20261107T223041626210Z-e1379041fa3b` |

### Decision: archive

- (a) objective > 130890 — **met** (130920), but 26 of the 27 trials that met it lose on the forward folds.
- (b) forward ≥ 48541 — **met** (48541, i.e. exactly the base; folds 4–5 are unchanged, so there is no forward evidence for the change at all).
- (c) total > 179431 with penalty ≤ 2250 — **met** (179461, penalty 250), by +30 = 0.017 %.
- (d) every single-step neighbour keeps ≥ 60 % of the gain — **not met**: the required −10 % neighbour (110210) returns exactly the base 179431, retaining 0 % of +30, and +25 % loses 1482. The gain lives on a knife-edge between two cooldown values and is a single fill, not a mechanism.

Conclusion: the hypothesis is **not supported**. Joint Bayesian search of the five jump-onset constants on this base does not honestly beat 179431; the base values (K 2, GAP 1, MAXD 1000, SLIP 0, COOL 100 000) are a genuine local optimum and `IMPJ_COOL_US` is flat at 179431 over every measured point from 26 743 to 116 333, so below ~122 000 it is not even a tuned constant. Nothing promoted, [best.json](best.json) records `archive`, validation/test untouched, no submission.

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 22:30 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 22:31 | Padias / cerit/qwen3.8-flash-next / medium | 120-trial TPE BO on folds 1–3, objective-only | best objective 131175; 27 beat the base objective, 26 of them fail the forward check; 1 candidate passes a–c at +30 |
| 2026-11-07 22:32 | Padias / cerit/qwen3.8-flash-next / medium | 6 neighbourhood runs on `IMPJ_COOL_US` of the +30 candidate | −10 % neighbour retains 0 % of the gain → criterion (d) fails → **archive**, base 179431 stands |
