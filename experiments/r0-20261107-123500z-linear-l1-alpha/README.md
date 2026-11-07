# r0-20261107-123500z-linear-l1-alpha

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Status: completed / archive (functional prototype; economics pending). Registered on isolated local integration main before measurements.
Parent: r0-20261107-121533z-linear-l1-alpha (unimplemented handoff registration); integration parent: handoff 01–08.

## Hypothesis
Functional linear-l1-alpha can meet the handoff technical contract. Economic acceptance requires positive matched deltas on two preregistered future-data validation blocks and zero penalty. No promotion before that evidence.

## Mechanism and protocol
Synthetic engineering data only now. No Round 1 or historical validation access. Fixed ridge alpha=1, horizon=50ms after 5ms, no grid; max top3 occupied-price ranks with common visible-price intersection deltas and missing masks. Midpoint last-observation at target, max staleness=10ms; censor beyond split or empty book. Train-only standardization. QAS qty1/H90/soft25 slopes .025/.120, hysteresis .30 and optional QI .65*spread*QI/2 clipped 2.5. GLFT audit H20/qty1, fixed-arrival fallback; no ODE or new intensity fitting. Paired controls share execution and cap. Integration candidate inventory-only QAS provisionally, fallback frozen soft25.

All new-data runs require manifest, origin/archive+CSV hash, access disclosure, chronological locked train/validation/final, purged labels, trial budget 1/model, prefix reconstruction and standard EOF drain. Final stays closed until shortlist frozen.

## Actual results
NOT RUN. Technical tests and actual-engine synthetic smoke pending. Economic new-data comparison NOT RUN. Full production resource limits and server sandbox unverified. No submission or push authorized.

## Implemented mechanism and actual technical results

Code: [`finalization_tools/learn.py`](../../finalization_tools/learn.py), [`features.py`](../../finalization_tools/features.py), local standalone execution template `template.py`. QI plus correctly signed exponentially accumulated OFI and market–market signed flow, both decayed with real dt, tau250ms and normalized by current L1 mean depth. Empty/crossed books reset state; dt0 has decay1. Fixed alpha1 ridge and single-QI ridge control fit standardization/intercept on train only. No nonlinear model or grid. Target mid(t+55ms)-mid(t+5ms), last observation <=target including all rows at equal target time; max staleness10ms. Empty observations and target>=segment end censor. Features see causal prefixes; labels never cross splits. 4 learning tests PASS including offline matrix/scalar/runtime parity for levels1/3. Synthetic model JSON and standalone files live in integration evidence; they are engineering examples, not user-data weights. CLI supports prepare/export/fit/runtime/score and paired comparison.

Evidence: [integration technical04](../r0-20261107-123500z-integration-artifacts/evidence/technical-04/summary.json). Economic results on forthcoming user data: **NOT RUN**. No promotion.

## Round 1 retest 2026-11-07

Aktuálne merania, kontroly a obmedzenia: [prevzatie plánov 01–12](../r1-20261107-133000z-plans-evaluation/README.md), [úplná train tabuľka](../r1-20261107-133000z-plans-evaluation/results.md). Pôvodná evidencia vyššie zostáva historická; žiadna nová promotion tohto artefaktu.
