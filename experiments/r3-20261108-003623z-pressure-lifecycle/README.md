# r3-20261108-003623z-pressure-lifecycle — Does an explicit pressure lifecycle improve decisions?

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T004508721067Z-c076af74539e](../runs/20261108T004508721067Z-c076af74539e/outcome.json) | r3-pressure-disabled-v2 | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Selhalo | — | — | — | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 0/5 folds; unknown duration; seconds unknown; flat-cold-start-market-history-eof-drain-v1; WARNING: missing or incomplete folds | — | — | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | pending — hodnocení není dokončené |
| [20261108T004509247300Z-86981a19efe1](../runs/20261108T004509247300Z-86981a19efe1/outcome.json) | r3-20261108-003623z-pressure-lifecycle-baseline | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Selhalo | — | — | — | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 0/5 folds; unknown duration; seconds unknown; flat-cold-start-market-history-eof-drain-v1; WARNING: missing or incomplete folds | — | — | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | pending — hodnocení není dokončené |
| [20261108T004538745514Z-085af8d52af4](../runs/20261108T004538745514Z-085af8d52af4/outcome.json) | r3-20261108-003623z-pressure-lifecycle-baseline | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 165590 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33118 | 4415.73 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14569.0; F2: 33737.0; F3: 62276.0; F4: 17996.0; F5: 37012.0 |
| [20261108T004539301557Z-50f90d6521a3](../runs/20261108T004539301557Z-50f90d6521a3/outcome.json) | r3-pressure-disabled-v2 | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 165590 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33118 | 4415.73 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14569.0; F2: 33737.0; F3: 62276.0; F4: 17996.0; F5: 37012.0 |
| [20261108T004710779212Z-1779a2c3ec4e](../runs/20261108T004710779212Z-1779a2c3ec4e/outcome.json) | r3-pressure-lifecycle-v2 | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 166935 | 6398 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33387 | 4451.6 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14888.0; F2: 34068.0; F3: 62394.0; F4: 18149.0; F5: 37436.0 |
| [20261108T004711333866Z-6bea83b82d04](../runs/20261108T004711333866Z-6bea83b82d04/outcome.json) | r3-pressure-instant-v2 | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 166634 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33326.8 | 4443.57 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14888.0; F2: 34032.0; F3: 62344.0; F4: 18134.0; F5: 37236.0 |
| [20261108T004747029680Z-c5b167a5a132](../runs/20261108T004747029680Z-c5b167a5a132/outcome.json) | r3-pressure-reversed-v2 | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 163879 | 6733 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 32775.8 | 4370.11 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15256.0; F2: 33109.0; F3: 62649.0; F4: 16561.0; F5: 36304.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| Member / model / effort | LufyCZ / gpt-6.1-sol / xhigh (session auto-detected) |
| Round / branch | 3 / `experiments/r3-20261108-003623z-pressure-lifecycle` |
| Registered | 2026-11-08 UTC, before new feature-outcome or policy measurements |
| Parent | [frozen joint6](../runs/20261108T001041609363Z-408918c3879a/request.json); source SHA-256 `1d9c33c2a5b30aadfb3c16cf7286706fa8ad68f1566db360999a097df3dbb780` |
| Dataset | [Round 3 locked manifest](../datasets/1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15.json) |
| Sources | [toolbox](../../tools/tape_toolbox.md), [rules](../../tools/tape_patterns.json), [prior failures](../KEY_FINDINGS.cs.md), [R2 quote-pause failure](../../archive/round2/research/ifj_niche_wave_20261107/RESULTS.cs.md) |
| Code | `baseline.py` byte-preserved parent; `strategy.py` proposed standalone implementation |

## 1. Hypothesis

If persistent matched-flow pressure identifies temporary adverse passive exposure, then limiting **new opening** quote quantity on the threatened side until causal recovery improves joint6 net PnL. A retained lifecycle may suppress noisy re-entry better than an instantaneous threshold. This is a new execution test of the already shipped illustrative toolbox rules, not evidence that prior simple flow-withdrawal failures have disappeared.

Fixed rules: signed matched volume / total matched volume over (t-100ms,t], minimum 20 lots; enter at +0.7 / -0.7 after 100ms uninterrupted valid-book history; exit at +0.2 / -0.2 respectively; 500ms observed timeout; 20ms cooldown. Empty book or >1s callback gap resets histories. Independent directional rules, no same-rule exit/re-entry on a callback. No thresholds fitted or selected from future outcomes.

Fixed budget: exactly five policies, each one five-fold expanding train-only run: original parent, augmented disabled parity control, lifecycle, instantaneous entry-threshold ablation (no hysteresis/timeout/cooldown), reversed-direction lifecycle. No further settings after inspecting outcomes. Lifecycle success requires >=2% aggregate net PnL gain, positive paired delta in >=3/5 folds, no increase in aggregate penalty or maximum sampled fold drawdown, disabled exact reproduction, and higher aggregate PnL than both ablations. This is a development screen, not statistical significance or promotion authorization. Failure closes this family.

Prior access: the session has already inspected the whole Round 3 train descriptively and observed episode counts; no real future labels were generated by the toolbox. Parent R3 development outcomes and historical failures were read. These are exposed development data, never an unseen confirmation.

Protocol: `expanding-walk-forward-v1`, five folds, initial train fraction 0.375, fit=fixed, model-available-us=1. R3 train [1095,3600000000) us only. Each scored fold starts a fresh flat account and cold online feature state; market/FIFO reconstruct from the full prefix. Frozen inherited weights predate R3, with their historical provenance limitations; no new coefficient-fitting claim. Validation/test stay closed. Use native engine and execution observer for all policies, with identical seeds/settings.

## 2. Proposed mechanism and analysis

Buy pressure limits new sell opening quantity; sell pressure limits new buy opening quantity. Existing quotes retain ordinary parent cancellation/queue behavior. Permit reducing quantity up to the remaining position after other same-side exposure. Preserve IOC takes, parent forecast, volatility protection, 5ms pending/cancel handling, risk checks and unwind unchanged. Recovery or observed timeout releases the cap. Candidate mode 0 disables the entire intervention.

The bounded online pressure recorder will be checked event-by-event against the toolbox reference on synthetic events and the existing train feature stream before policy outcomes. Own orders are excluded from quote-validity tests; public trades include all visible matches, so the trading replay can depart from the market-only reference through our own activity. Record this limit rather than claiming identical counterfactual tapes.

Supplementary analysis, fixed before measurement: pressure entry drift after 5ms latency over a further 100ms; one-lot touch crossing proxy using the book strictly before activation timestamps; no execution/PnL claim. Analyse only the same scored fold windows, reset detector state/warmup at their boundaries, purge targets at fold end, and censor invalid-book/continuity gaps or >100ms stale endpoints. Neutral controls: first eligible callback per 100ms bucket with |flow ratio|<=0.2 and >=20 lots, matched within fold, 60s time block, spread bucket (1/2/3+) and volume bucket (20–99/100–499/500+). Aggregate case-minus-control contrasts within those fixed cells and record missing matches. No random split, no fitting or parameter selection. The policy comparison is the economic test.

## 3. Results after running

Decision: **archive this policy family after the fixed screen**. The tool produced actionable evidence, but the policy's +0.812% gain falls below the registered 2% minimum. No thresholds were changed, no further variants were run, and nothing was promoted or submitted.

### Policy results

These are sums of five fresh-account scored windows (37.5 minutes), not a continuous full-tape PnL. `experiment.py compare` accepted all four comparisons against the new matched parent. [Machine decision](decision.json), [run IDs](run_index.json), [disabled stream parity](disabled_parity.json).

| Policy | Net PnL | Delta | Wins vs parent | Penalty | Max sampled fold DD | Filled lots | Runtime s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [parent](../runs/20261108T004538745514Z-085af8d52af4/outcome.json) | 165590 | +0 | 0/5 | 500 | 6598 | 431012 | 21.57 |
| [disabled](../runs/20261108T004539301557Z-50f90d6521a3/outcome.json) | 165590 | +0 | 0/5 | 500 | 6598 | 431012 | 21.32 |
| [lifecycle](../runs/20261108T004710779212Z-1779a2c3ec4e/outcome.json) | 166935 | +1345 | 5/5 | 500 | 6398 | 426728 | 24.39 |
| [instant](../runs/20261108T004711333866Z-6bea83b82d04/outcome.json) | 166634 | +1044 | 5/5 | 500 | 6598 | 427062 | 24.10 |
| [reversed](../runs/20261108T004747029680Z-c5b167a5a132/outcome.json) | 163879 | -1711 | 2/5 | 300 | 6733 | 406240 | 21.53 |

Lifecycle paired deltas: **+319, +331, +118, +153, +424**. Its +1,345 gain (+0.812%) occurs in all five folds, with equal 500 penalty and sampled drawdown falling from 6,598 to 6,398. The instantaneous rule gains +1,044; retaining lifecycle state contributes another +301 in aggregate, of which +200 occurs in the final fold. Reversed direction loses 1,711 overall, despite lower penalty. This supports the chosen direction in this development test, without establishing independent robustness or an optimal exit.

The disabled control reproduces every fold's complete metric dictionary, PnL curve hash, ordered action digest and ordered private-event digest. The bounded port matches all **1,439,836** market-only reference observations, **32,334** causal transitions and **16,167** entries ([parity](parity.json)); this is a correctness result, not a prediction result. Synthetic checks cover guard/warmup, hysteresis, timeout, gaps, cooldown, reducing capacity, queue retention, all constructor modes and activation-time ties.

### Signal and execution-cost diagnostic

[Analysis manifest](analysis/manifest.json), [result](analysis/result.json), [fold summaries](analysis/summary.csv), [matched folds](analysis/matched_folds.csv), [sample labels](analysis/samples.csv.gz), [matched cases](analysis/matched_cases.csv.gz).

There are **10,108** pressure entries in the five scored windows; **10,093** mature labels, **13** gap/invalid censors and **2** fold-boundary censors. **9,487** valid entries have a matched neutral comparison; unmatched cases remain visible rather than being silently dropped.

After 5ms latency, the next 100ms directional midpoint move averages **+0.1611 ticks**. Mean matched excess drift is **+0.1436 ticks**, positive in every fold (0.0710, 0.1102, 0.2412, 0.0986, 0.1868). But the one-lot touch crossing proxy averages **−1.1562 ticks**. The useful separation is observable direction versus an executable-cost hurdle: this rule does not justify a naive 100ms taker.

Endpoints use the last book strictly before entry+5ms and entry+105ms, matching pending-user-actions-before-market-row ordering. The proxy submits no orders and ignores their impact; actual policy PnL above is the execution test. Neutral matches reuse a small number of controls and do not remove every confounder; labels and windows overlap. No IID confidence or causal-effect claim is made.

### What this establishes and what it does not

The toolbox made a condition/action/termination claim reproducible, exposed why naive taking fails a spread-cost check, and enabled a small positive quote-cap test with two falsifying controls. The tested lifecycle is a candidate mechanism retained here, not a new active strategy. Its screen failed, so the family stops. “Optimal” thresholds and termination, transfer to a later round/private tape, significance and untouched confirmation remain unproved. Our own fills can alter future matching and the public flow seen by the live recorder; the market-only diagnostic is not a substitute for the strategy replay.

### Reproduce

Use `check_pressure.py <feature-pack>` for full-stream port parity; run each registered config from `run_index.json` with `python experiment.py run --config <config> --fit fixed --model-available-us 1 --observe-execution` (five expanding folds and 0.375 initial fraction are defaults). `analyse.py <feature-pack> <new-output-dir>` uses the frozen plan and creates the supplementary labels. Existing outputs and runner records must not be overwritten. Sources and captured engine/settings/environment are in each linked central run's `request.json` and `source/`.


### Progress

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 00:38 UTC | LufyCZ / gpt-6.1-sol / xhigh | Registered fixed budget and controls; inspected prior failure reports | Not run |

Preflight notes: the initial full worktree exhausted disk before checks or measurement; sparse checkout recovered space without changing original data. The first four registered augmented configs remain unrun: the loader requires explicit optional constructor parameters, corrected before measurement; their replacement IDs end in `-v2`. No outcome-informed change.

### Closure checkpoint

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 00:49 UTC | LufyCZ / gpt-6.1-sol / xhigh | Completed five policies and fixed diagnostic; failed predeclared gain screen | Archive; +0.812% lifecycle, no parameter search or promotion |

Operational failures retained centrally: first baseline/disabled attempts failed before any fold because sparse checkout removed their ignored dataset symlink. The link was restored and identical candidates retried; see `failed_attempts` in run_index.json. No partial economic outcome informed a change. The endpoint self-check initially used runpy without the helper directory on sys.path; it passed with the documented direct-script environment before analysis.
