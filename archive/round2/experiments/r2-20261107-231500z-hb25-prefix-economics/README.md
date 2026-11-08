# r2-20261107-231500z-hb25-prefix-economics

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T231645174494Z-036b801fce08](../runs/20261107T231645174494Z-036b801fce08/outcome.json) | r2-20261107-231500z-hb25-prefix-economics-hb-agree | Dominik Huml · gpt-6.1-sol · high | 88ff641e / train | Dokončeno | 176035 | 3413 | 200 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 35207 | 4694.27 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 33250.0; F2: 53767.0; F3: 42665.0; F4: 21950.0; F5: 24403.0 |
| [20261107T231645174622Z-4b477a04d939](../runs/20261107T231645174622Z-4b477a04d939/outcome.json) | r2-20261107-231500z-hb25-prefix-economics-sparse | Dominik Huml · gpt-6.1-sol · high | 88ff641e / train | Dokončeno | 175994 | 3413 | 200 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 35198.8 | 4693.17 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 33250.0; F2: 53949.0; F3: 42424.0; F4: 21991.0; F5: 24380.0 |
| [20261107T231645183429Z-2427cbdfbd79](../runs/20261107T231645183429Z-2427cbdfbd79/outcome.json) | r2-20261107-231500z-hb25-prefix-economics-hb-off | Dominik Huml · gpt-6.1-sol · high | 88ff641e / train | Dokončeno | 176779 | 3223 | 200 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 35355.8 | 4714.11 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 33472.0; F2: 54156.0; F3: 42279.0; F4: 22201.0; F5: 24671.0 |
| [20261107T231645190556Z-0931dea7cb5f](../runs/20261107T231645190556Z-0931dea7cb5f/outcome.json) | r2-20261107-231500z-hb25-prefix-economics-baseline | Dominik Huml · gpt-6.1-sol · high | 88ff641e / train | Dokončeno | 175994 | 3413 | 200 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 35198.8 | 4693.17 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 33250.0; F2: 53949.0; F3: 42424.0; F4: 21991.0; F5: 24380.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Member Dominik Huml / gpt-6.1-sol / high. Parent implements the necessary economic follow-through of the six Astra/high audits; registered before corrected market measurement.

## 1. Hypothesis

The exact user IFJ/HB25 policy can be measured causally inside locked train by replacing only HB25 literals with the verified first1350s fit from ../r2-20261107-230400z-hb25-gauntlet-forecast/fit.json. This is a newly fitted model, not the exact attachment or its hidden score. IFJ15 literals remain frozen and retain their source-declared first1350s origin and unresolved extraction recipe mismatch; no claim to have reproduced their fit. All HB25 information intervals end by1349998568us.

Five expanding evaluation windows, initial fraction0.375, current Round2 train[67,3600000000)us only, through experiment.py run --config without --split, --fit fixed --model-available-us1350000000. The original1350s-prefix model stays fixed in every window; no claim of per-fold coefficient refitting. All paired models have identical fit provenance, engine, data and scoring plan. No validation/test/full-tape replay or submission.

Predeclared baseline: user attachment SHA25680123c78a02edd419ea54ac8f56a12fae1ae91990617984d51311229084ec9da, replace COEF_HB/INTERCEPT_HB with prefix fit and repair only invalid HB25 history compaction. Alternatives: (1) HB_ON0 isolates second forecast; (2) HB_AGREE1 requires IFJ sign agreement; (3) SPARSE_UNWIND fix already demonstrated in inventory audit, identical weights. No grids or tuning after outcomes.

Economic contribution gate: positive paired total, >=4/5 wins, penalty no higher, maximum sampled fold drawdown <=1.10baseline. Baseline is newly fitted and must not be compared numerically to181377 old policy or the approximately490k public full estimate. Hidden validation excluded from all tuning. No automatic promotion based on train.

## 2. Mechanism and verification

Known HB25 compaction failure: fast pointer>50000 while slow pointer1 gives cut0; subtracting cut-1 increments pointers without removal and causes IndexError. Proposed fix: compact only if slow pointer>2, preserving the existing deletion/rebasing semantics otherwise. Verify failed-before actual engine witness; passing-after both engines; prediction equivalence to a no-compaction reference on long generated histories crossing window/prune boundaries. Preserve exact original file and fit evidence. Existing cancellation alternatives are not silently applied.

Use native engine, latency5ms, depth20, free inventory100, hard1000, penalty10000/s; BLAS1. Immutable captured runner receipts; exact source/data/environment identities. Feature-verification L0/L1/L2: actual crash replay, forecast/history equivalence, AST-only allowed changes, risk consumer tests, paired fold metrics. No server resource certification.

## 3. Actual results

Not run at registration. All failures and successful artifacts retained.

## Completed parent results

All four registered native runs completed5/5 folds,20 scored replays in total. Paired `experiment.py compare` accepted all three alternatives against the same baseline. Every run captured the same source/environment/engine settings and fixed model availability1350000000us. No suffix was replayed. The four runs took48.04–53.11s each while run concurrently; these are recorded runtimes, not a standalone benchmark or speedup claim.

| Model | PnL | Delta | Winning folds | Penalty | Fills / lots | Max sampled fold DD | Run |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| baseline | 175994 | 0 | 0/5 | 200 | 4891 / 515226 | 3413 | [20261107T231645190556Z-0931dea7cb5f](../runs/20261107T231645190556Z-0931dea7cb5f/outcome.json) |
| hb-off | 176779 | 785 | 4/5 | 200 | 4852 / 510036 | 3223 | [20261107T231645183429Z-2427cbdfbd79](../runs/20261107T231645183429Z-2427cbdfbd79/outcome.json) |
| hb-agree | 176035 | 41 | 2/5 | 200 | 4874 / 514762 | 3413 | [20261107T231645174494Z-036b801fce08](../runs/20261107T231645174494Z-036b801fce08/outcome.json) |
| sparse | 175994 | 0 | 0/5 | 200 | 4891 / 515226 | 3413 | [20261107T231645174622Z-4b477a04d939](../runs/20261107T231645174622Z-4b477a04d939/outcome.json) |

HB_OFF paired fold deltas are+222,+207,-145,+210,+291. Its+785 is+0.446% of this baseline and meets the predeclared local gate, with identical penalty and lower maximum sampled fold DD. This is a small contribution on already explored train, not statistical significance, a full-tape result, a hidden-validation claim or an automatic replacement of the user's model. It does not establish that HB25 is generally harmful: the weights here were newly prefix-fit, and the original full-train model is a different artifact.

HB_AGREE adds41 with only2/5 wins, failing the contribution gate. Sparse unwind has identical five PnL curves and summary metrics here; its synthetic liveness benefit remains established, but no market improvement is demonstrated in these windows. Reservations are deliberately not applied: the old-model controls lost11453 when reserving cancel exposure, and those scores do not transfer to this model.

### Crash fix and retained artifact

The repaired guard requires `fp[4] > 2` before existing HB flow compaction. Original failing regression:2/2 tests raise the expected IndexError. Fixed regression:2/2 pass natively and2/2 on Python reference, including actual50005-event engine replay and dense-history forecasts equal to an unpruned reference through100ms/10s/60s windows. This is a proven robustness repair; its frequency or economic cost on real tape was not measured. These tests remain experiment-local, outside default CI discovery; `test_hb_history.py` is the explicit runner.

`strategy.py` is the user policy with only prefix-fit COEF_HB/INTERCEPT_HB and the compaction guard changed; AST check verifies that restriction. `hb-off.py`, `hb-agree.py`, and `sparse.py` are separate standalone alternatives. The original exact attachment is untouched at ../../research/ifj_fast_gauntlet_20261107/baseline_hb25.py. No learned feature semantics or original IFJ15 weights were silently changed. All files retain legal no-argument construction and complete native runner receipts; server sandbox/resource certification is not claimed.

### Decision and limits

Retain all artifacts and the small HB_OFF local contribution; no automatic strategy promotion or submission. All scores are five reset accounts within R2train, not continuous490k public-full. HB25 uses one verified1350s prefix fit held fixed across the five expanding score windows, not per-fold refitting. The inherited IFJ15 first1350s provenance is source-declared; reproducing its historical fit still differs by0.048561363. The public tape and strategy family have prior tuning exposure. No new hidden/validation/test access.

Attribution: source audits/prefix fit by Dominik Huml / gpt-6-astra / high; crash repair, independent fit recheck and all four economic runs by Dominik Huml / gpt-6.1-sol / high. Source verification, failed-before/passed-after receipts, fit, exact batch commands, immutable run sources/metadata/results/PnL curves and compare outputs are retained. Generated catalog and its12 tests must pass after parent integration.

### User closeout — 2026-11-07 23:27 UTC

Decision: **archive**. The user judged the small observed differences insufficient to continue or promote a trading strategy and requested pushing the retained experiments to main and closing the work. Keep all measured results, the predeclared gate outcome, failure evidence and reusable mechanisms; this decision does not relabel the measured+785 delta or the reproduced crash. No further research, promotion or submission is planned. Closeout: Dominik Huml / gpt-6.1-sol / high.
