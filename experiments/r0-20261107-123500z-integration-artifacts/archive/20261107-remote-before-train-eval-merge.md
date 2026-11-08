# r0-20261107-123500z-integration-artifacts

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Status: completed / archive (functional prototype; economics pending). Registered on isolated local integration main before measurements.
Parent: r0-20261107-121533z-integration-artifacts (unimplemented handoff registration); integration parent: handoff 01–08.

## Hypothesis
Functional integration-artifacts can meet the handoff technical contract. Economic acceptance requires positive matched deltas on two preregistered future-data validation blocks and zero penalty. No promotion before that evidence.

## Mechanism and protocol
Synthetic engineering data only now. No Round 1 or historical validation access. Fixed ridge alpha=1, horizon=50ms after 5ms, no grid; max top3 occupied-price ranks with common visible-price intersection deltas and missing masks. Midpoint last-observation at target, max staleness=10ms; censor beyond split or empty book. Train-only standardization. QAS qty1/H90/soft25 slopes .025/.120, hysteresis .30 and optional QI .65*spread*QI/2 clipped 2.5. GLFT audit H20/qty1, fixed-arrival fallback; no ODE or new intensity fitting. Paired controls share execution and cap. Integration candidate inventory-only QAS provisionally, fallback frozen soft25.

All new-data runs require manifest, origin/archive+CSV hash, access disclosure, chronological locked train/validation/final, purged labels, trial budget 1/model, prefix reconstruction and standard EOF drain. Final stays closed until shortlist frozen.

## Actual results
NOT RUN. Technical tests and actual-engine synthetic smoke pending. Economic new-data comparison NOT RUN. Full production resource limits and server sandbox unverified. No submission or push authorized.

## Implemented mechanism and actual technical results

Working candidate: inventory-only QAS (`candidate.py`), fallback frozen soft25 (`fallback.py`). Selection is provisional engineering readiness, not promotion or a final submission selection. Candidate source SHA256 2a0502c723ec278fe17f1fce97f5fb9310574ac9c3326b226b7891be520c3b3a; fallback b61ef37ac768bb4a4e4e4cd2c51446f488b6faa7782c64a927ce891ecb8faec7. Both byte-identical to tested sources. Shortlist with full source hashes: `shortlist.json`. 86 existing tests PASS after portable integration fixes. New suites:4 learning +17QAS inventory +17QAS alpha +4GLFT PASS; two unsafe-cap skips. Fifteen actual official CLI runs in final technical04 (6 learned,2inventory,2alpha,3GLFT,2integration), with original result/metadata, immutable strategies, provenance/settings/hash/source commit, stdout/stderr/runtime, comparison and endpoint parity. Synthetic penalties0. New-data CLI prepare including gzip/archive identity and validation-score paths PASS. Test runs technical01–04 retained, including entry-point correction history; original-audit01 retains the four expected original failures. The first unarchived learning unit invocation had a wrong staleness expectation (5ms is valid under10ms), corrected before final evidence. Existing-suite-before retains the missing accelerator-import and dashboard EOF failures; existing-suite-after is86PASS. Source engine is unchanged. No production resource test or server sandbox acceptance; no live submission/API/token/final-selection work. Read NEW-DATA.md for commands.

Evidence: [integration technical04](../r0-20261107-123500z-integration-artifacts/evidence/technical-04/summary.json). Economic results on forthcoming user data: **NOT RUN**. No promotion.

## Round 1 retest 2026-11-07

Aktuálne merania, kontroly a obmedzenia: [prevzatie plánov 01–12](../r1-20261107-133000z-plans-evaluation/README.md), [úplná train tabuľka](../r1-20261107-133000z-plans-evaluation/results.md). Pôvodná evidencia vyššie zostáva historická; žiadna nová promotion tohto artefaktu.
