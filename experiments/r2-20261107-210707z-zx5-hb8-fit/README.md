# Zx5 — complete causal HB8 fit adapter

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6-astra · xhigh. Zpětně doplněno v [attribution.json](../attribution.json): Zx5 report progress rows and actual session attribution; technical synthetic checks only, no economic run..

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-210707z-zx5-hb8-fit / 2 |
| Member / model / reasoning effort | LufyCZ / gpt-6-astra / xhigh |
| Branch | `experiments/r2-20261107-210707z-zx5-hb8-fit` |
| Parent | [Zx4](../r2-20261107-205019z-zx4-forecast-scale/README.md), original HB8 |
| Baseline | Frozen strategies/hybrid_mm_hb8.py SHA e1cfb6f564f6d8abc7ae9e4710987ee817d3d8d418a66c27240940924250c257 |
| Scope | Shared evaluator, explicit recipe CLI, fit module, comparison identity, tests, documentation; no active strategy edits |

## 1. Hypothesis

A complete fit adapter can preserve the audited original feature contract and prohibit fit information crossing a fold boundary. Technical criterion: exact feature parity, causal perturbation tests, same-timestamp label endpoints, training-mask containment and complete artifact application pass; existing fixed/HB25 evaluation remains compatible. **No economic measurement/PnL claim in Zx5.** Zx6 registers that separately.

Audited dimensions: 25 base + 52 extra + 18 EMA + 35 robust = 130, not the source proposal's 103. Full historical R/U training recipe unavailable; this is a new explicit `hb8-ols-v1` recipe, not a claim of exact historical refitting.

## 2. What works and how

Implemented and synthetically verified. Use frozen online methods on market-only callbacks, disable order-producing methods only during feature extraction. Sample first valid callback at least 50ms after previous sample. Label last valid market-only mid at t+1.005s minus at t+5ms, including all same-timestamp events. EOF incomplete labels excluded. Feature history begins at locked train start (67us on R2), conservatively covering unbounded EMA/history; no finite nominal lookback substitution. All fits call Fold.training_mask(information_start, information_end). Expanding only, extra embargo 0; actual interval end controls purge. Extraction ends at the latest allowed fit-prefix boundary, each fold mask selects only its own prefix. Score features/gates/accounts reset; market FIFO reconstructed without callbacks before score.

Fixed numerical recipe, no sweep: raw-unit NumPy least squares rcond=1e-8, training target demeaned. Base25 plus intercept; U_BASE explicitly same base fit; U130 plus intercept split into U_COEF25/U_ECOEF105 and U_EINTERCEPT=0; R alternatives fit the same 25 features with zero intercept separately at spread=1 and spread>1, using the same prefix-demeaned target. Keep U_MIX=.5, U_PREFIX_BASE=True, online gate timing/loss/deadband and execution unchanged. Rank deficiency uses declared truncated least-norm solution; record ranks and singular values. Require >131 total eligible rows; each R subset needs >25, otherwise use the corresponding historical frozen R coefficient vector and record fallback/count (no silent inferred weights). No feature scaling, winsorization, regression sweep, new alpha or sizing.

Archive complete learned weights/intercepts/blend, mask hash, counts, actual information interval extrema, feature/source identity and recipe. Cache keys include candidate source and params, recipe/evaluator/engine sources, data, prefix and environment. Changed feature code must explicitly update/verify recipe contract. Immutable candidates capture all sources. Future normalization/label changes require separate recipes and hypotheses.

## 3. Actual results

**Technical checks passed; adapter accepted, no PnL claim.** Budget: synthetic/mechanical checks only, zero public data batches. Technical acceptance permits separate Zx6 registration; no promotion/submission or validation/test access.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07T21:07:07.326947+00:00 | LufyCZ / gpt-6-astra / xhigh | Recipe preregistration | not run |

### Completed technical evidence

Five targeted fit tests pass on both native and Python reference. Twenty evaluator tests (including complete five-fold runner integration on a synthetic tape), seven workflow tests and twelve catalog tests pass. The native backend was explicitly asserted. Online 130-vector equality, same-timestamp endpoints, incomplete labels, future feature/label mutation outside the mask, whole-prefix history rejection, sparse R fallback, artifact dimensions and changed-source rejection are covered. Evidence in tests-*.txt and tests/test_hb8_fit.py; no Round2 economic batch ran. The recipe is explicit; auto remains unchanged.

No claim of improved returns, callback performance or private-market generalization. Full public tape is already explored. Next: separately registered Zx6 remote fixed-HB8 vs complete-prefix-refit comparison, with a fresh same-source fixed control.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07T21:11:07+00:00 | LufyCZ / gpt-6-astra / xhigh | Synthetic fit/native/reference and runner tests | Passed; no economic measurement |
