# Combine the new order-placement forecast with established execution fixes

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Dominik Huml · gpt-6-astra · xhigh · 2026-11-08. Entire public R4 TRAIN only.
No Arena submission. Source is Matyas Krejza's `fair_value_rider.py` from local
`origin/clean/round4`, first authored in `f77774722`. Expected full R4 score
1,264,598.70; SHA-256 `5ce0b05ba19e7d779d85fab6f8581696b05b0abb0037defeb885ec027272ba90`.
The OPF weights and prior policy tuning used the whole R4 tape; these scores
are in-sample development evidence, not held-out performance.

## Hypotheses and fixed comparison

1. Mechanics already measured in other sessions may add to the new forecast:
   volatile IOC cooldown 20 ms, fair-value quote coefficient 0.3, ride direction
   from the side that actually closes the spread, and ride timeout 90 ms.
   Run this one combined set; no new parameter search.
2. Calm takes still subtract the FV signal. Check whether it adds information
   over the new OPF blend, then activity-match the threshold on first-half
   observations. Gate before simulation: second-half 1 s IC gain >=0.01 for
   calm, spread-one opportunities. If it passes, compare CT_FV alone and CT_FV
   plus the mechanics. Existing OPF weights stay fixed.

OFF must reproduce every baseline result field. Native simulator, 5 ms latency,
100/1000 position limits and 10,000/s penalty. Assessment uses net PnL,
paired nonoverlapping 60 s blocks, both halves, five 1200 s segments, sampled
drawdown and exact penalty. A demonstrated gain requires t >=2 and a positive
second half; no widening after an inconclusive result. The 2% standard remains
the threshold for promotion, not just a nominally larger score.

Verification: isolated control paths / regression in the new forecast or ride
lifecycle / exact replay parity, direct direction-condition examples, activity
matching and real simulator ablation / recorded net PnL with risk accounting.

## Results

**Not run. Cancelled by the user's explicit closeout instruction before any
simulation, fit or code variant was started.** Only the hypothesis and source
reference above are retained. No performance result or recommendation from this
proposal exists. The copied upstream source and receipt were removed from this
unexecuted proposal; the hashes and original upstream commit identify them.
