# r0-20261107-123500z-glft-correctness-audit

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Status: completed / archive (functional prototype; economics pending). Registered on isolated local integration main before measurements.
Parent: r0-20261107-121533z-glft-correctness-audit (unimplemented handoff registration); integration parent: handoff 01–08.

## Hypothesis
Functional glft-correctness-audit can meet the handoff technical contract. Economic acceptance requires positive matched deltas on two preregistered future-data validation blocks and zero penalty. No promotion before that evidence.

## Mechanism and protocol
Synthetic engineering data only now. No Round 1 or historical validation access. Fixed ridge alpha=1, horizon=50ms after 5ms, no grid; max top3 occupied-price ranks with common visible-price intersection deltas and missing masks. Midpoint last-observation at target, max staleness=10ms; censor beyond split or empty book. Train-only standardization. QAS qty1/H90/soft25 slopes .025/.120, hysteresis .30 and optional QI .65*spread*QI/2 clipped 2.5. GLFT audit H20/qty1, fixed-arrival fallback; no ODE or new intensity fitting. Paired controls share execution and cap. Integration candidate inventory-only QAS provisionally, fallback frozen soft25.

All new-data runs require manifest, origin/archive+CSV hash, access disclosure, chronological locked train/validation/final, purged labels, trial budget 1/model, prefix reconstruction and standard EOF drain. Final stays closed until shortlist frozen.

## Actual results
NOT RUN. Technical tests and actual-engine synthetic smoke pending. Economic new-data comparison NOT RUN. Full production resource limits and server sandbox unverified. No submission or push authorized.

## Implemented mechanism and actual technical results

Original `strategies/glft_ofi.py` is unchanged; exact hash in `original-sha256.txt`, original source history in handoff. This is an AS/GLFT-style approximation, not the full GLFT ODE system. Four regression tests fail on preserved original and pass on repaired source: multiple orders at best aggregation, serial ladder cap, failed modify through the actual engine, and bounded distance state (41 half-tick bins0–20). Rejected accepted-order actions retain live residual and clear retiring state; late failed cancel after terminal fill cannot resurrect it. Serial sends check current same-side reservations including retiring quotes; occupied pending/retiring slots block replacement. OFI decay uses real seconds, volatility uses squared movement/actual positive dt and time-dependent decay; dt0 is not a fake1ms. ACCEPTED does not start exposure: only observed visible resting state does. Exposure before first public confirmation and invisible intervals is censored, not reconstructed. Fixed k1.5 fallback and online_fit_enabled=False; this audit establishes no new intensity calibration. Public trade observations distinguish maker/taker quantities and match counts; private per-match quantities alone update ledger and partial-match count. Runtime role counters omit EOF matches with no subsequent public callback: use full CLI trades diagnostics for complete maker/taker totals including EOF. Distances are static quote buckets, not a claim of unbiased exposure-calibration data. No full ODE, queue hazard fit or online fit value claim.

Evidence: [integration technical04](../r0-20261107-123500z-integration-artifacts/evidence/technical-04/summary.json). Economic results on forthcoming user data: **NOT RUN**. No promotion.

## Round 1 retest 2026-11-07

Aktuálne merania, kontroly a obmedzenia: [prevzatie plánov 01–12](../r1-20261107-133000z-plans-evaluation/README.md), [úplná train tabuľka](../r1-20261107-133000z-plans-evaluation/results.md). Pôvodná evidencia vyššie zostáva historická; žiadna nová promotion tohto artefaktu.
