# r3-20261108-025100z-c003-circuit-breaker

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## Hypothesis
On C003 independently, raw market spread >=3 or callback mid jump >=10 ticks triggers a 3-second cooldown. Cancel ordinary passive orders; block new passive entries and permit only inventory-reducing IOC quantities during cooldown. Empty market side also triggers cooldown. Preserve emergency unwind.

Parent: current strategies/hybrid_mm_r3_regime_fv.py, SHA256 f8857abc3ec6c251e5265c7e742e66bcc6aa2555fc770550c526f5ff9f0f1b8d.
Member olexamatej / gpt-6.1-sol / medium (session attribution detector).

## Protocol and budget fixed before measurement
Remote HTTP runner, Round 3 dataset 1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15; five expanding train folds, initial fraction .375, default remote automatic fitting identically for parent and variants. Inspect actual worker requests before claiming comparison. Prefix-reconstructed market, cold accounts each fold; inherited feature and label contracts/embargo. User explicitly requests remote eval under runner guide, which also performs exposed full-tape diagnostic with uploaded weights; this is not independent holdout evidence. No organizer submission.

Budget: fresh C003 baseline, augmented OFF parity, strict inventory ON, independent circuit ON (four remote jobs total); no grid or combinations. Inventory first, circuit second. Success: >=2% net WF gain, >=3/5 paired wins, penalty and maximum sampled fold drawdown no higher than matched baseline. OFF must reproduce parent metrics and curves when available. Engineering safety and risk/PnL tradeoffs reported separately; no automatic promotion.

## Mechanism
On C003 independently, raw market spread >=3 or callback mid jump >=10 ticks triggers a 3-second cooldown. Cancel ordinary passive orders; block new passive entries and permit only inventory-reducing IOC quantities during cooldown. Empty market side also triggers cooldown. Preserve emergency unwind.
Flags remain optional; accepted results only may change active recommendation.

## Results
Not run.
