# r2-20261107-221000z-ifj-stack — IFJ jump-k2 + FAIR_K 0.7 + gated-take forecast confidence

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padias · claude-opus-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T220727874394Z-ca79d090e285](../runs/20261107T220727874394Z-ca79d090e285/outcome.json) | r2-20261107-221000z-ifj-stack-jk2-fk07 | Padias · claude-opus-5-5 · high | 88ff641e / train | Dokončeno | 177456 | 3211 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 35491.2 | 4732.16 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34091.0; F2: 53013.0; F3: 41812.0; F4: 23765.0; F5: 24775.0 |
| [20261107T220727913453Z-736a614e2f98](../runs/20261107T220727913453Z-736a614e2f98/outcome.json) | r2-20261107-221000z-ifj-stack-jk2 | Padias · claude-opus-5-5 · high | 88ff641e / train | Dokončeno | 175644 | 3311 | 200 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 35128.8 | 4683.84 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 33510.0; F2: 52170.0; F3: 41886.0; F4: 23237.0; F5: 24841.0 |
| [20261107T220727916844Z-7d4540870684](../runs/20261107T220727916844Z-7d4540870684/outcome.json) | r2-20261107-221000z-ifj-stack-jk2-fk07-cf | Padias · claude-opus-5-5 · high | 88ff641e / train | Dokončeno | 179431 | 3099 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 35886.2 | 4784.83 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 33970.0; F2: 54490.0; F3: 42430.0; F4: 23804.0; F5: 24737.0 |
| [20261107T220727918797Z-e72af52b3bf5](../runs/20261107T220727918797Z-e72af52b3bf5/outcome.json) | r2-20261107-221000z-ifj-stack-ifj | Padias · claude-opus-5-5 · high | 88ff641e / train | Dokončeno | 173027 | 3311 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 34605.4 | 4614.05 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 31808.0; F2: 52505.0; F3: 40641.0; F4: 23242.0; F5: 24831.0 |
| [20261107T222126329940Z-3353d0ad99da](../runs/20261107T222126329940Z-3353d0ad99da/outcome.json) | r2-20261107-221000z-ifj-stack-jk2-fk07-cf-rv | Padias · claude-opus-5-5 · high | 88ff641e / train | Dokončeno | 181165 | 3099 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 36233 | 4831.07 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34885.0; F2: 54265.0; F3: 41971.0; F4: 24258.0; F5: 25786.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-221000z-ifj-stack / 2 |
| Team member / model / reasoning effort | Padias / claude-opus-5-5 / high (team lead session) |
| Branch | `main` (no strategy development branch: the four uploads are frozen combinations of existing code) |
| Created | 2026-11-07 22:10 UTC |
| Parents | [insert-fair-jump-mm](../r2-20261107-205200z-insert-fair-jump-mm/README.md) (IFJ and LufyCZ's jump-k2 `final/ifj_jumpk2.py`, commit `b38b0bd`); [passive-calibration](../r2-20261107-201000z-passive-calibration/README.md) (FAIR_K map on IFJ, branch `experiments/r2-20261107-201000z-passive-calibration` @ `a0cbe15`); [ifj-forecast-confidence](../r2-20261107-215000z-ifj-forecast-confidence/README.md) (branch `experiments/r2-20261107-215000z-ifj-forecast-confidence` @ `d7e2770`) |
| Baseline | IFJ `strategies/insert_fair_mm.py` SHA-256 `425774f3…7823` (= `final/ifj_selected.py`): remote walk-forward 173027 |
| Experimental code | [uploads/](uploads/): `ifj.py`, `jk2.py`, `jk2-fk07.py`, `jk2-fk07-cf.py`; [manifest.json](manifest.json) with SHA-256 |
| Decision | **candidate for team review, not promoted**: +6404 over IFJ and +1975 over jump-k2 + FAIR_K 0.7, but the registered "all 5 folds above IFJ" criterion misses by 94 in fold 5 |

## 1. Hypothesis

Registered after exploratory measurement (see below), so this record is a re-measurement of frozen files, not a pre-registered test.

Three IFJ changes were each measured on IFJ alone on the remote walk-forward and act on different parts of the policy: LufyCZ's jump-k2 onset takes (175644), `FAIR_K` 0.6 → 0.7 for the passive fair-value skew (175129; neighbours 0.65 / 0.75 also above IFJ), and insert-count forecast confidence applied only to volatility-gated takes, `CF_MODE 1, CF_TAKE 1, CF_TAKE_G 1, CF_N 28, CF_MINC 0.2` (175006; CF_N 26 / 30 also above IFJ). **If** they are combined, **then** the walk-forward exceeds IFJ (173027) and jump-k2 + FAIR_K 0.7 (177456), with every fold above the IFJ folds and penalty ≤ 2250, because their gains are largely independent.

- Prior exposure: the lead ran these combinations before registering (runs `20261107T215725971686Z-5d99cd4686b1` 177456, `20261107T220401596059Z-0345f5b2bdac` 179431, plus `FAIR_K` 0.65/0.75, `CF_N` 26/30 and fill-toxicity stacking probes; recorded only in the runner's job store). All component settings were selected on the same five folds, so the stacked gain is optimistic.
- Protocol: remote upload runner, default expanding walk-forward (5 folds, initial fraction 0.375, Round 2 train only), forecast coefficients fixed literals fitted on [0, 1350) s. Validation and test not opened. No arena submission.

## 2. Mechanism

- `jk2.py`: LufyCZ's `final/ifj_jumpk2.py`, byte-identical to `origin/main` at `b38b0bd` (IMPJ_K 2, IMPJ_GAP 1, IMPJ_MAXD 1000, TAKE_SLIP_TH 1.5).
- `jk2-fk07.py`: `jk2.py` with line 71 `FAIR_K = 0.6` → `FAIR_K = 0.7` (only diff).
- `jk2-fk07-cf.py`: `jk2-fk07.py` plus the diff of `ifj-forecast-confidence`'s `strategy_ifj.py` against `strategies/insert_fair_mm.py` (6 hunks, applied cleanly). Defaults `CF_MODE 1, CF_SKEW 0, CF_TAKE 1, CF_TAKE_G 1, CF_N 28, CF_MINC 0.2, CF_TAKE_MIN 0`: while the 2 s volatility gate is on, the take margin is divided by c = max(min(1, inserts in the last 100 ms / 28), 0.2), so takes on thin insert flow need a stronger forecast. `CF_MODE 0` reproduces `jk2-fk07.py` exactly (177456).

## 3. Results

Remote walk-forward, frozen uploads, recorded by [remote_batch.py](remote_batch.py) as client receipts under `experiments/runs/` ([results.json](results.json)):

| Upload | Run | Total | Folds | Penalty | Folds > IFJ | Fills |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| ifj | [20261107T220727918797Z-e72af52b3bf5](../runs/20261107T220727918797Z-e72af52b3bf5/outcome.json) | 173027 | 31808 / 52505 / 40641 / 23242 / 24831 | 250 | — | 4852 |
| jk2 | [20261107T220727913453Z-736a614e2f98](../runs/20261107T220727913453Z-736a614e2f98/outcome.json) | 175644 | 33510 / 52170 / 41886 / 23237 / 24841 | 200 | 3 | 4853 |
| jk2-fk07 | [20261107T220727874394Z-ca79d090e285](../runs/20261107T220727874394Z-ca79d090e285/outcome.json) | 177456 | 34091 / 53013 / 41812 / 23765 / 24775 | 250 | 4 | 4493 |
| **jk2-fk07-cf** | [20261107T220727916844Z-7d4540870684](../runs/20261107T220727916844Z-7d4540870684/outcome.json) | **179431** | 33970 / 54490 / 42430 / 23804 / 24737 | 250 | 4 | 4472 |
| **jk2-fk07-cf-rv** | [20261107T222126329940Z-3353d0ad99da](../runs/20261107T222126329940Z-3353d0ad99da/outcome.json) | **181165** | 34885 / 54265 / 41971 / 24258 / 25786 | 250 | 5 | 4241 |

All four reproduce the earlier exploratory runs exactly.

Exploratory probes (lead, before registration; runner job store only): FAIR_K on jk2 0.65 → 176104, 0.75 → 176454; CF_N on jk2-fk07 26 → 178340, 30 → 178594; adding the fill-toxicity gate (`r2-20261107-215000z-ifj-fill-toxicity`, 0.2 s markout) to jk2-fk07 → 178023 (+567, 2/5 folds), so it was left out.

### Conclusion and decision

- Supported: the stack is the highest remote walk-forward measured so far, +6404 (+3.7 %) over IFJ and +1975 over jk2 + FAIR_K 0.7, with flat neighbourhoods for both added settings and lower sampled drawdown (3099 vs 3311).
- Not met: "every fold above IFJ" fails in fold 5 (24737 vs 24831, −94). Fold 5 is also slightly below jk2 alone (24841).
- Unknown: the component settings were selected on these folds; no untouched holdout exists for this combination. Full-tape and check-window behaviour were not measured here.
- Decision: **candidate for team review** (LufyCZ owns jump-k2 and the IFJ line). Not copied into `strategies/` or `active.json`; no submission.

### Full tape (follow-up, Padi142 / claude-sonnet-5-5 / high, 22:17 UTC, user-requested)

Continuous replay of the whole 100-minute Round 2 tape on the native simulator, using the frozen uploads. It includes the explored [3600, 6000) window, so it is development evidence, not a holdout. Raw result: [results-full-tape/jk2-fk07-cf.json](results-full-tape/jk2-fk07-cf.json); dashboard record: [whole-dataset-results.json](whole-dataset-results.json).

| Candidate | Walk-forward (5 reset folds) | Full tape | Penalty (full) | Fills (full) |
| --- | ---: | ---: | ---: | ---: |
| jk2 + FAIR_K 0.7 (`jk2-fk07`) | 177456 | **481670.05** | 666.95 | 11765 |
| jk2 + FAIR_K 0.7 + gated-take confidence (`jk2-fk07-cf`) | **179431** | 468065.05 | 666.95 | 11680 |

- The confidence stack leads on the walk-forward benchmark by +1975 but is **13605 lower** on the continuous tape (−2.8 %), with the same penalty and 85 fewer fills. The walk-forward advantage did not transfer to the full tape here.
- `jk2-fk07` reuses the replay from [r2-20261107-220800z-ifj-jumpk2-fk07-remeasure](../r2-20261107-220800z-ifj-jumpk2-fk07-remeasure/README.md): its upload is byte-identical to that strategy (SHA-256 `03a46317…`).
- This answers the "Unknown" above for the full tape only; the check window was not separated. Folds reset accounts and the full tape does not, so the two numbers are not directly comparable; their ordering is the point. The decision above is unchanged: candidate for review, and this result argues for caution before preferring the confidence stack.

### Addendum 2026-11-07 22:25 UTC: slow-volatility elevated-regime pull

`uploads/jk2-fk07-cf-rv.py` adds the mechanism of [ifj-regime-params](../r2-20261107-215000z-ifj-regime-params/README.md) (branch `experiments/r2-20261107-215000z-ifj-regime-params`): when 30 s realized volatility exceeds `RV_TH` 1.05 while the 2 s gate is off, the forecast pull threshold becomes `PULL_TH_E` 0.35 instead of 0.6. Its diff against `strategies/insert_fair_mm.py` was applied to `jk2-fk07-cf.py`; the take-margin and fair-value hunks were merged by hand because the confidence change touches the same lines (the elevated overrides compose with the confidence factor `ks`); the `stats()` debug hunk was omitted. With `RV_TH 0` the file reproduces 179431 exactly (exploratory run `20261107T222045585288Z-aff19c4858d7`).

On IFJ alone the mechanism gave 175141 (+2114). On the stack (exploratory lead runs, then the frozen receipt above):

| Variant on jk2-fk07-cf | Total | Folds | Folds > 179431 run |
| --- | ---: | --- | ---: |
| RV_TH 0 (off) | 179431 | 33970 / 54490 / 42430 / 23804 / 24737 | — |
| **RV_TH 1.05, PULL_TH_E 0.35** | **181165** | 34885 / 54265 / 41971 / 24258 / 25786 | 3 |
| RV_TH 1.0 | 181009 | 35050 / 54282 / 41802 / 24258 / 25617 | 3 |
| RV_TH 1.1 | 180964 | 34885 / 53902 / 42027 / 24258 / 25892 | 3 |
| PULL_TH_E 0.3 | 180952 | 35116 / 54005 / 42046 / 24121 / 25664 | 3 |
| PULL_TH_E 0.4 | 179936 | 34073 / 54342 / 42280 / 23922 / 25319 | 3 |

+1734 over the stack, every neighbour above 179431; folds 2–3 dip slightly (−225 / −459), consistent with the fold-3 regression the source experiment reported. 181165 is 5/5 folds above IFJ. Same caveats as above: settings selected on these folds; candidate for team review, not promoted. Note for the source experiment: its `FAIR_K_E` and `EDGE1_E` overrides produced byte-identical results at different values on IFJ, so only `PULL_TH_E` is shown to matter.

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:57–22:04 | Padias / claude-opus-5-5 / high | Exploratory stacking probes on the runner (jk2 × FAIR_K, + fill-toxicity, + confidence) | 177456 / 178023 / 179431 |
| 2026-11-07 22:10 | Padias / claude-opus-5-5 / high | Register; frozen re-measurement of four uploads with receipts | exact reproduction; 179431; fold-5 criterion misses by 94; candidate for review |
| 2026-11-07 22:17 | Padi142 / claude-sonnet-5-5 / high | Full-tape replay of the frozen uploads, user-requested | jk2-fk07 481670; jk2-fk07-cf 468065 (-13605) |
| 2026-11-07 22:20–22:25 | Padias / claude-opus-5-5 / high | Add slow-vol elevated-regime pull to the stack; neighbours; frozen receipt | 181165 (run `20261107T222126329940Z-3353d0ad99da`) |

## User-requested full-tape confirmation of commit124e92be

Local native replay after user switched from unavailable remote full-tape mode: [full report and receipts](full-native-124e92be/README.md). One continuous account over the entire exposed Round2, unchanged frozen coefficients; no refit/tuning. Attribution: olexamatej / gpt-6.1-sol / medium.

| Source | Full net PnL | Delta IFJ | Penalty |
| --- | ---: | ---: | ---: |
| ifj | 470459.05 | +0.00 | 916.95 |
| jk2 | 480099.05 | +9640.00 | 916.95 |
| jk2-fk07 | 481670.05 | +11211.00 | 666.95 |
| jk2-fk07-cf | 468065.05 | -2394.00 | 666.95 |

## Synthetic L2 oracle diagnostic

User requested `synthetic-data.csv`: [conditional snapshot oracle](synthetic-l2-oracle/README.md) gives711828 at+/-100, or850240 net at+/-1000 after450000 penalty. Original IFJ PnL is not identifiable from these aggregated L2 snapshots, so no strategy-capture ratio is claimed.
