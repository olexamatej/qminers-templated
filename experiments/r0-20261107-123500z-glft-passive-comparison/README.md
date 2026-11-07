# r0-20261107-123500z-glft-passive-comparison

Status: planned / pending. Registered on isolated local integration main before measurements.
Parent: r0-20261107-121533z-glft-passive-comparison (unimplemented handoff registration); integration parent: handoff 01–08.

## Hypothesis
Functional glft-passive-comparison can meet the handoff technical contract. Economic acceptance requires positive matched deltas on two preregistered future-data validation blocks and zero penalty. No promotion before that evidence.

## Mechanism and protocol
Synthetic engineering data only now. No Round 1 or historical validation access. Fixed ridge alpha=1, horizon=50ms after 5ms, no grid; max top3 occupied-price ranks with common visible-price intersection deltas and missing masks. Midpoint last-observation at target, max staleness=10ms; censor beyond split or empty book. Train-only standardization. QAS qty1/H90/soft25 slopes .025/.120, hysteresis .30 and optional QI .65*spread*QI/2 clipped 2.5. GLFT audit H20/qty1, fixed-arrival fallback; no ODE or new intensity fitting. Paired controls share execution and cap. Integration candidate inventory-only QAS provisionally, fallback frozen soft25.

All new-data runs require manifest, origin/archive+CSV hash, access disclosure, chronological locked train/validation/final, purged labels, trial budget 1/model, prefix reconstruction and standard EOF drain. Final stays closed until shortlist frozen.

## Actual results
NOT RUN. Technical tests and actual-engine synthetic smoke pending. Economic new-data comparison NOT RUN. Full production resource limits and server sandbox unverified. No submission or push authorized.
