# C006 historical R2 + R3 HB25 refit

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: olexamatej · gpt-6.1-sol · medium.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T041200243740Z-99fc8b03567e](../runs/20261108T041200243740Z-99fc8b03567e/outcome.json) | r3-20261108-043000z-c006-r2r3-C001-v2 | olexamatej · gpt-6.1-sol · medium | 1021586b / train | Dokončeno | 207356 | 9178 | 465.6 | expanding-walk-forward-v1 / fit=hb25-r2r3-ols-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 41471.3 | 5529.51 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 29676.53; F2: 36327.0; F3: 72875.0; F4: 24471.87; F5: 44006.0 |
| [20261108T041201729092Z-e25dc6c9a608](../runs/20261108T041201729092Z-e25dc6c9a608/outcome.json) | r3-20261108-043000z-c006-r2r3-control-v2 | olexamatej · gpt-6.1-sol · medium | 1021586b / train | Dokončeno | 194798 | 9220 | 460.47 | expanding-walk-forward-v1 / fit=hb25-all-trades-ols-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 38959.5 | 5194.6 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 26979.53; F2: 30089.0; F3: 67392.0; F4: 26601.0; F5: 43736.0 |
| [20261108T041358141655Z-017da84eb04f](../runs/20261108T041358141655Z-017da84eb04f/outcome.json) | r3-20261108-043000z-c006-r2r3-final-r2r3 | olexamatej · gpt-6.1-sol · medium | 1021586b / train | Selhalo | — | — | — | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 60 min; seconds [0.001095,3600); flat-cold-start-market-history-eof-drain-v1 | — | — | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261108T041359755550Z-452a85f8206b](../runs/20261108T041359755550Z-452a85f8206b/outcome.json) | r3-20261108-043000z-c006-r2r3-final-control | olexamatej · gpt-6.1-sol · medium | 1021586b / train | Selhalo | — | — | — | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 60 min; seconds [0.001095,3600); flat-cold-start-market-history-eof-drain-v1 | — | — | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## Hypothesis and mechanism

User explicitly requested a special C06/C006 run trained on historical R2 and
current R3, R3 validation, and a standalone Python file for manual submission.
Equal-observation-weight historical data may stabilize HB25 coefficients. No
policy grid. All current C006 execution, FV_COEF and R3_COEF remain fixed.
Only the main COEF/INTERCEPT are refitted. This is not refitting every C006 overlay.

## Frozen protocol

- Full explored R2 [0.000067,5999.996014) seconds, separately extracted with the
  all-trades flow contract. No R2-to-R3 feature/label transitions. Information
  intervals contained in each tape; no cross-boundary labels.
- R3 development: standard five expanding folds, initial fraction .375, inside
  locked train [0.001095,3600). R2 is historical and available to every fold.
- Control: exact C006 source with normal R3-only all-trades prefix fitting;
  reproduce `20261108T032230344895Z-99406cc293d3` per-fold PnL and curves.
- Gain counts only if >=2%, paired 30-second block t>=2, no greater penalty or
  maximum sampled fold drawdown. No widening after noise, no automatic promotion.
- Freeze final weights using all legal R3 train and full R2, then compare against
  an otherwise identical R3-only fit on validation [3600,4800), as explicitly
  requested. Validation has prior exposure: this is additional confirmation,
  not an untouched holdout. Test [4800,5999.994334) stays closed.
- Save the exact validated file with literal coefficients; no Arena submission.

Attribution detected by runner: olexamatej / gpt-6.1-sol / medium.
Historical extraction: `prepare_history.py`; QR artifact `r2-hb25-history.json`
contains 2,169,469 eligible R2 rows and original dataset/extraction hashes.

## Results

Development completed; stopped on the user's explicit request to push immediately. R3 validation was not run. Exact control reproduces every parent
fold metric and PnL curve hash ([parity](control-parity.json)).

| Fit | R3 train WF sum | Penalty | Maximum sampled fold DD |
| --- | ---: | ---: | ---: |
| R3 only | 194797.53 | 460.47 | 9220 |
| Full historical R2 + expanding R3 | 207356.40 | 465.60 | 9178 |

Delta +12558.87 (+6.447%), conservative paired t=2.3733, 95% CI
[2187.16,22930.58]. Positive folds 4/5; fold deltas +2697,+6238,+5483,
-2129.13,+270. Excluding three largest absolute blocks leaves +7895.87.
Calm delta +6356.87, volatile +6202.00. PnL and significance gates pass;
the strict no-penalty-increase gate fails by 5.13. No automatic promotion.

Central runner records: [pooled](../runs/20261108T041200243740Z-99fc8b03567e/request.json),
[control](../runs/20261108T041201729092Z-e25dc6c9a608/request.json).
[Paired statistics](wf-paired.json), [comparison](wf-compare.json).
Registration v1 captured the old evaluator before integration and was superseded
by v2 before any run. Neither registration represents an additional tuned variant.

The hypothesis is historical-sample stabilization, not a new predictive feature.
No feature selection or grid was performed. The pooled design uses the verified
HB25 feature contract, so a separate new-feature screen is not applicable.


## User-requested stop and handoff

The user cancelled remaining evaluation and requested a Git push. Both continuous
train replays of frozen sources were terminated with SIGTERM; their immutable
runner records retain exit -15. They are user-interrupted attempts, not measured
strategy failures. No validation or test replay was started. No holdout result
can be claimed. Do not use partial train logs as a score.

The prepared standalone handoff is [c006_r2r3_submit.py](c006_r2r3_submit.py),
SHA-256 `7629f85b201e4677f4fb4c41ac0e190947367ef25dd65cf6c2bddc50536ccec3`,
51409 bytes. It contains the full R2 + legal R3 train HB25 fit as literals; other
C006 overlays and execution are unchanged. [Artifact checks](artifact-check.json)
verify constructor, size and AST equivalence except COEF/INTERCEPT. This exact
full-train fitted source has not completed a replay or R3 validation.

[Attribution/explanation](wf-explain.json) replays both completed WF records and
checks their PnL: +8554.50 spread capture, +4008 inventory carry, +1.50 final mark,
-5.13 penalty, zero unexplained. One-second markout-PnL paired t=2.22. This
supports a development contribution but the strict penalty budget still fails.
Decision: retain research result and manual-submission artifact; no promotion.
No Arena submission was performed. Evaluator validation: 29 unit tests passed.
