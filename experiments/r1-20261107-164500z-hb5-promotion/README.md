# HB5 promotion

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## Hypothesis
Combine take-replace gating and causal online calibration with the ENTRY rule to improve Round 1 PnL. Existing research is preserved in the source campaign.

## Mechanism and artifact
Promoted byte-identical from `r1-20261107-144000z-push-1m/candidates/hb5.py` in the research checkout to `strategies/hybrid_mm_hb5.py`. No parameter changes.

## Observed results and decision
Existing native-engine receipts: full PnL 696155.20; reset validation 141106.90; old tape 272607.00. Penalties are included. Validation is exposed development data, not a fresh holdout. Old-tape HB2 was 276670, so cross-market superiority is not demonstrated. Promote at the user's explicit request; no competition submission. No new backtest or tests were run for this promotion, as requested.

Source SHA-256: `f2747b98c75305e9d73efcecb9fdb62bce862259ee73be3e5bfa43cc7609bd58`.
