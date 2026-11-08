# r3-20261108-031001z-c006-all-trades

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: olexamatej · gpt-6.1-sol · medium.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T031944781182Z-23a087ceb9b8](../runs/20261108T031944781182Z-23a087ceb9b8/outcome.json) | r3-20261108-031001z-c006-all-trades-baseline | olexamatej · gpt-6.1-sol · medium | 1021586b / train | Dokončeno | 194619 | 9220 | 410.47 | expanding-walk-forward-v1 / fit=hb25-ols-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 38923.7 | 5189.83 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27164.53; F2: 30233.0; F3: 67625.0; F4: 26364.0; F5: 43232.0 |
| [20261108T032230344895Z-99406cc293d3](../runs/20261108T032230344895Z-99406cc293d3/outcome.json) | r3-20261108-031001z-c006-all-trades-C001 | olexamatej · gpt-6.1-sol · medium | 1021586b / train | Dokončeno | 194798 | 9220 | 460.47 | expanding-walk-forward-v1 / fit=hb25-all-trades-ols-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 38959.5 | 5194.6 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 26979.53; F2: 30089.0; F3: 67392.0; F4: 26601.0; F5: 43736.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: olexamatej / gpt-6.1-sol / medium (detected).

## Hypothesis and mechanism

Processing all market trades before book validity checks may improve PnL relative to current C006. Keep trade.timestamp_us, ask-positive/bid-negative signs, market-taker filtering and 100ms/300ms/1s/3s/10s windows. No delayed ingestion, no double count; advance/trim windows on invalid callbacks too.

## Preregistered protocol

See [plan.json](plan.json). Two uploads, exact current baseline and corrected source. Five expanding train folds, initial fraction .375; matched remote automatic fit. Minimum gain 2%, paired block t >= 2; penalties and maximum sampled fold drawdown must not increase. No tuning grid or automatic promotion. Control: exact current source plus valid-book parity regression. Historical local baseline is context only; remote baseline is freshly measured. Remote automatic continuous replay is an exposed diagnostic, excluded from the development decision.

## Results

Completed locally; see the final local results below. Remote attempts and their failures are preserved as historical evidence.

Remote baseline completed: **194618.53** summed train WF PnL, run `20261108T031423815536Z-404d56c2fecb`. Corrected source rejected before allocation: `HB25 feature computation changed; update and verify its training adapter`. Raw uploads/results retained, failures included. Delta and paired t are **unavailable**, not zero. Remote `/health` reports `full_tape_enabled=false`; no validation/test replay ran.

A distinct `hb25-all-trades-ols-v1` adapter is prepared in this change. It preserves old baseline fitting and constructs corrected training flow from every market trade with its original timestamp. Auto selection checks audited ASTs for ingestion, feature computation and callback. Tests check online/training flow parity and reject mutated contracts. Deployment is required before retrying the two corrected uploads; baseline scores remain evidence for their exact original remote evaluator. Re-run baselines too if deployment changes unrelated behavior. No performance promotion.

## Local continuation authorized by user

Remote deployment unavailable; user explicitly requests local evaluation instead. Fresh baseline and corrected policy both use native simulator and same five expanding train folds (.375), with respective audited HB25 fit recipes. Use original local worker records and PnL curves for paired block statistics; remote headline scores are context only. No validation/test.

## Completed local results

Decision: retain the user-requested ingestion correctness fix; **no demonstrated performance improvement** and no performance promotion. Both the 2% gain and paired t >= 2 gates fail; penalties also increase. No sweep or further tuning.

| Policy | Train WF PnL | Penalty | Maximum sampled fold DD |
| --- | ---: | ---: | ---: |
| Exact current baseline | 194618.53 | 410.47 | 9220.00 |
| Corrected ingestion + matching prefix fit | 194797.53 | 460.47 | 9220.00 |

Delta **+179.00 (+0.092%)**, paired block **t=0.139**, 95% CI [-2349.13, +2707.13]. Positive folds: 2/5; fold deltas: -185.0, -144.0, -233.0, 237.0, 504.0. Removing the three largest absolute 30s blocks leaves -319.00.

Local baseline matches all five remote fold metrics and curve hashes exactly: **True**. Seven new regression tests and 24 existing evaluation tests pass; the catalog check is clean. User-reported 11,031 skipped lots motivated the fix; that exact volume is not independently re-counted here.

Original local worker evidence: [baseline](../runs/20261108T031944781182Z-23a087ceb9b8/request.json), [corrected](../runs/20261108T032230344895Z-99406cc293d3/request.json). [Comparison and paired screen](local-screen.md), [full paired statistics](local-paired.json), [summary](summary.json). Every fit is prefix-only, 5 expanding train folds, initial fraction .375; native simulator, same data/risk/delay settings, cold accounts. The corrected recipe changes training flow consistently with runtime flow, so this measures the corrected/refitted policy rather than a fixed-coefficient ingestion-only ablation. No validation/test evaluation or Arena submission.

### Attribution of the difference

`experiment.py explain` replays both frozen runs and verifies recorded PnL. Rounded decomposition: -31 spread capture, +310 inventory carry, -50 final-mark adjustment, -50 penalty; 1s markout-PnL t=0.49. Neither markout comparison gives strong mechanism evidence. [Full explanation evidence](local-explain.json). First action divergence is F1 at 1350.026736 s: refitting changes coefficients, so the difference is not restricted to callbacks immediately after an incomplete book.
