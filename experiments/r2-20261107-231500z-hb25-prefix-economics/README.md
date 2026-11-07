# r2-20261107-231500z-hb25-prefix-economics

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Member Dominik Huml / gpt-6.1-sol / high. Parent implements the necessary economic follow-through of the six Astra/high audits; registered before corrected market measurement.

## 1. Hypothesis

The exact user IFJ/HB25 policy can be measured causally inside locked train by replacing only HB25 literals with the verified first1350s fit from ../r2-20261107-230400z-hb25-gauntlet-forecast/fit.json. This is a newly fitted model, not the exact attachment or its hidden score. IFJ15 literals remain frozen and retain their source-declared first1350s origin and unresolved extraction recipe mismatch; no claim to have reproduced their fit. All HB25 information intervals end by1349998568us.

Five expanding evaluation windows, initial fraction0.375, current Round2 train[67,3600000000)us only, through experiment.py run --config without --split, --fit fixed --model-available-us1350000000. The original1350s-prefix model stays fixed in every window; no claim of per-fold coefficient refitting. All paired models have identical fit provenance, engine, data and scoring plan. No validation/test/full-tape replay or submission.

Predeclared baseline: user attachment SHA25680123c78a02edd419ea54ac8f56a12fae1ae91990617984d51311229084ec9da, replace COEF_HB/INTERCEPT_HB with prefix fit and repair only invalid HB25 history compaction. Alternatives: (1) HB_ON0 isolates second forecast; (2) HB_AGREE1 requires IFJ sign agreement; (3) SPARSE_UNWIND fix already demonstrated in inventory audit, identical weights. No grids or tuning after outcomes.

Economic contribution gate: positive paired total, >=4/5 wins, penalty no higher, maximum sampled fold drawdown <=1.10baseline. Baseline is newly fitted and must not be compared numerically to181377 old policy or the approximately490k public full estimate. Hidden validation excluded from all tuning. No automatic promotion based on train.

## 2. Mechanism and verification

Known HB25 compaction failure: fast pointer>50000 while slow pointer1 gives cut0; subtracting cut-1 increments pointers without removal and causes IndexError. Proposed fix: compact only if slow pointer>2, preserving the existing deletion/rebasing semantics otherwise. Verify failed-before actual engine witness; passing-after both engines; prediction equivalence to a no-compaction reference on long generated histories crossing window/prune boundaries. Preserve exact original file and fit evidence. Existing cancellation alternatives are not silently applied.

Use native engine, latency5ms, depth20, free inventory100, hard1000, penalty10000/s; BLAS1. Immutable captured runner receipts; exact source/data/environment identities. Feature-verification L0/L1/L2: actual crash replay, forecast/history equivalence, AST-only allowed changes, risk consumer tests, paired fold metrics. No server resource certification.

## 3. Actual results

Not run at registration. All failures and successful artifacts retained.
