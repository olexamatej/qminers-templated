# r0-20261107-123500z-qas-inventory-price

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Status: completed / archive (functional prototype; economics pending). Registered on isolated local integration main before measurements.
Parent: r0-20261107-121533z-qas-inventory-price (unimplemented handoff registration); integration parent: handoff 01–08.

## Hypothesis
Functional qas-inventory-price can meet the handoff technical contract. Economic acceptance requires positive matched deltas on two preregistered future-data validation blocks and zero penalty. No promotion before that evidence.

## Mechanism and protocol
Synthetic engineering data only now. No Round 1 or historical validation access. Fixed ridge alpha=1, horizon=50ms after 5ms, no grid; max top3 occupied-price ranks with common visible-price intersection deltas and missing masks. Midpoint last-observation at target, max staleness=10ms; censor beyond split or empty book. Train-only standardization. QAS qty1/H90/soft25 slopes .025/.120, hysteresis .30 and optional QI .65*spread*QI/2 clipped 2.5. GLFT audit H20/qty1, fixed-arrival fallback; no ODE or new intensity fitting. Paired controls share execution and cap. Integration candidate inventory-only QAS provisionally, fallback frozen soft25.

All new-data runs require manifest, origin/archive+CSV hash, access disclosure, chronological locked train/validation/final, purged labels, trial budget 1/model, prefix reconstruction and standard EOF drain. Final stays closed until shortlist frozen.

## Actual results
NOT RUN. Technical tests and actual-engine synthetic smoke pending. Economic new-data comparison NOT RUN. Full production resource limits and server sandbox unverified. No submission or push authorized.

## Implemented mechanism and actual technical results

`strategy.py`: standalone inventory-only maker, H90/soft25/qty1, provisional piecewise .025/.120 slopes and .30 tick hysteresis; `control.py`: same execution with both skew slopes0. Keep within ±(1+hysteresis) of continuous target; an unsafe crossing overrides keep. Targets are positive integers with passive clamp; price changes retire and wait for confirmation before re-entry. Size reduction uses confirmed FIFO-preserving modify. New-order and existing-residual room are separate calculations. Side reservations include pending sends, cancels and modifies, never net opposite sides. One slot/side; queue unknown stays None. Flags for volatility, queue toxicity, risk/speculative IOC exist but reject enabling until their separately tested contributions are integrated. Parameters are explicit constructor attributes; modify a copy, hash it and preregister any new trial. 18 tests run:17PASS,1 intentionally unsafe-cap test skipped because conservative validation prevents that send. Actual-engine tests cover per-match accounting, partial cancel/modify races, equal timestamp ordering, cutoff visibility, pending slots, existing cap, empty recovery and hysteresis. Control/candidate synthetic CLI +1/+1 only.

Evidence: [integration technical04](../r0-20261107-123500z-integration-artifacts/evidence/technical-04/summary.json). Economic results on forthcoming user data: **NOT RUN**. No promotion.

## Round 1 retest 2026-11-07

Aktuálne merania, kontroly a obmedzenia: [prevzatie plánov 01–12](../r1-20261107-133000z-plans-evaluation/README.md), [úplná train tabuľka](../r1-20261107-133000z-plans-evaluation/results.md). Pôvodná evidencia vyššie zostáva historická; žiadna nová promotion tohto artefaktu.
