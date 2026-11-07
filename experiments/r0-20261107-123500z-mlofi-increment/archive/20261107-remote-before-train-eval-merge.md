# r0-20261107-123500z-mlofi-increment

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Status: completed / archive (functional prototype; economics pending). Registered on isolated local integration main before measurements.
Parent: r0-20261107-121533z-mlofi-increment (unimplemented handoff registration); integration parent: handoff 01–08.

## Hypothesis
Functional mlofi-increment can meet the handoff technical contract. Economic acceptance requires positive matched deltas on two preregistered future-data validation blocks and zero penalty. No promotion before that evidence.

## Mechanism and protocol
Synthetic engineering data only now. No Round 1 or historical validation access. Fixed ridge alpha=1, horizon=50ms after 5ms, no grid; max top3 occupied-price ranks with common visible-price intersection deltas and missing masks. Midpoint last-observation at target, max staleness=10ms; censor beyond split or empty book. Train-only standardization. QAS qty1/H90/soft25 slopes .025/.120, hysteresis .30 and optional QI .65*spread*QI/2 clipped 2.5. GLFT audit H20/qty1, fixed-arrival fallback; no ODE or new intensity fitting. Paired controls share execution and cap. Integration candidate inventory-only QAS provisionally, fallback frozen soft25.

All new-data runs require manifest, origin/archive+CSV hash, access disclosure, chronological locked train/validation/final, purged labels, trial budget 1/model, prefix reconstruction and standard EOF drain. Final stays closed until shortlist frozen.

## Actual results
NOT RUN. Technical tests and actual-engine synthetic smoke pending. Economic new-data comparison NOT RUN. Full production resource limits and server sandbox unverified. No submission or push authorized.

## Implemented mechanism and actual technical results

Implementation shares the explicitly parameterized `Features(levels=3)` and learning pipeline from the L1 parent, not an empty placeholder. See `parameters.json`. Top3 means occupied visible market-price ranks, not tick offsets: rank2/3 on each side contributes a signed price-aligned quantity delta/current L1 depth, common-visibility mask, and tick distance from current best. New/missing/out-of-cutoff prices reset delta and mask; no inferred cancellation when a price exits view. Rank shifts retain only common-price comparisons; no complete-book claim. Same purged label, fixed alpha and execution comparator as L1. Feature cutoff/reset test and synthetic scalar export parity PASS. Same chronological manifest, one fit per family; separate contribution requires matched L1 vs top3 replay on future data.

Evidence: [integration technical04](../r0-20261107-123500z-integration-artifacts/evidence/technical-04/summary.json). Economic results on forthcoming user data: **NOT RUN**. No promotion.

## Round 1 retest 2026-11-07

Aktuálne merania, kontroly a obmedzenia: [prevzatie plánov 01–12](../r1-20261107-133000z-plans-evaluation/README.md), [úplná train tabuľka](../r1-20261107-133000z-plans-evaluation/results.md). Pôvodná evidencia vyššie zostáva historická; žiadna nová promotion tohto artefaktu.
