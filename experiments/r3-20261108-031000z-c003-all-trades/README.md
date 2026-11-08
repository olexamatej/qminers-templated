# r3-20261108-031000z-c003-all-trades

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: olexamatej / gpt-6.1-sol / medium (detected).

## Hypothesis and mechanism

Processing all market trades before book validity checks may improve PnL relative to current C003. Keep trade.timestamp_us, ask-positive/bid-negative signs, market-taker filtering and 100ms/300ms/1s/3s/10s windows. No delayed ingestion, no double count; advance/trim windows on invalid callbacks too.

## Preregistered protocol

See [plan.json](plan.json). Two uploads, exact current baseline and corrected source. Five expanding train folds, initial fraction .375; matched remote automatic fit. Minimum gain 2%, paired block t >= 2; penalties and maximum sampled fold drawdown must not increase. No tuning grid or automatic promotion. Control: exact current source plus valid-book parity regression. Historical local baseline is context only; remote baseline is freshly measured. Remote automatic continuous replay is an exposed diagnostic, excluded from the development decision.

## Results

Pending.

Remote baseline completed: **194339.53** summed train WF PnL, run `20261108T031423803917Z-857b1ef0ab8f`. Corrected source rejected before allocation: `HB25 feature computation changed; update and verify its training adapter`. Raw uploads/results retained, failures included. Delta and paired t are **unavailable**, not zero. Remote `/health` reports `full_tape_enabled=false`; no validation/test replay ran.

A distinct `hb25-all-trades-ols-v1` adapter is prepared in this change. It preserves old baseline fitting and constructs corrected training flow from every market trade with its original timestamp. Auto selection checks audited ASTs for ingestion, feature computation and callback. Tests check online/training flow parity and reject mutated contracts. Deployment is required before retrying the two corrected uploads; baseline scores remain evidence for their exact original remote evaluator. Re-run baselines too if deployment changes unrelated behavior. No performance promotion.
