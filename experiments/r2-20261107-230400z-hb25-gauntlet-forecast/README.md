# r2-20261107-230400z-hb25-gauntlet-forecast

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Member: Dominik Huml. Registration: gpt-6.1-sol / high. Assigned worker: gpt-6-astra / high.

## 1. Hypothesis

Adversarial, bounded examination can expose a reproducible defect or a demonstrable policy contribution in the current IFJ leader. Lane: Audit causal feature/label boundaries and original-weight provenance; independently reproduce prefix features/OLS. Compare at most two causal forecast calibration alternatives, only with honest availability and compatible fitting. Do not refit on full tape.

Parent: ../r2-20261107-225200z-niche-inventory-value/README.md and ../../research/ifj_deep_research_20261107/REPORT.cs.md. Baseline: ../../research/ifj_fast_gauntlet_20261107/baseline_hb25.py, SHA256 80123c78a02edd419ea54ac8f56a12fae1ae91990617984d51311229084ec9da. User corrected exact target to attached regime-switch IFJ with gated HB25. Prior181377 baseline belongs to another policy and is not this target. Hidden validation score is excluded from tuning; user-estimated public full490k is unverified and is not WF evidence.

Round 2 CSV SHA256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4; train [67,3600000000) us only. Five expanding folds, initial fraction 0.375; baseline identical plan. IFJ literals state first1350s fit; HB25 learned literals require separate provenance/availability audit before causal-score claims. Never invent availability; unresolved provenance limits to technical evidence until resolved. A changed feature contract needs a verified corresponding fitter. Validation/test remain closed.

Success for policy contribution: positive total paired delta, at least 4/5 winning folds, no higher penalty, sampled max drawdown <=1.10 baseline. Defect success: minimal reproducible input and actual observed mismatch to documented contract. All trials including failures retained; no automatic promotion or submission.

## 2. Mechanism and verification

Proposed, not measured. Worker fills concrete hypothesis and predeclares alternatives before running. Native simulator; 5ms; depth20; free position100; hard1000; penalty10000/s. One active simulation per worker, BLAS threads1; no simulator or shared-runner edits. Feature-verification: behavior examples, causal/value relationships, synthetic lifecycle histories as relevant, actual native run receipts and paired folds. Synthetic performance is not market evidence.

## 3. Actual results

Not run. Decision pending. Worker owns this report and experiment directory on isolated branch; main catalog integrated by parent. Exact model/effort and outcomes recorded per attempt.

## Source correction before new measurements

User supplied exact standalone strategy on2026-11-07; parent compared AST and found a different IFJ policy with an extra HB25 volatile-state trigger. Original attempts stay with original IDs; no relabelling. This new report is registered before corrected-source measurements.

### Completed forecast audit — exact corrected source

**Source correction confirmed. No corrected-target economic measurement was made.** The exact attached model is preserved byte-for-byte as [source.py](source.py), SHA256 `80123c78a02edd419ea54ac8f56a12fae1ae91990617984d51311229084ec9da`. Old-target scores remain exclusively in [the superseded report](../r2-20261107-230000z-gauntlet-forecast/README.md); they do not evaluate this source. Hidden-validation score and estimated public full score were excluded from tuning and comparison. Attribution throughout: Dominik Huml / gpt-6-astra / high.

#### Proven blocker: HB weights contain the requested evaluation interval

All25 `COEF_HB` literals and `INTERCEPT_HB` match [the parent fit receipt](hb25-parent-fit.json) **exactly**. The recovered [parent fitter](hb25-parent-fitter.py) calls the repository HB25 adapter with cutoff3600000000us. Receipt:1290711 training rows, first60000857us, last3598990512us; label endpoint extends1005000us, to3599995512us. This is the Round2 all-train fit, not the first1350s fit and not the Round1 fit asserted by a stale comment in the archived parent strategy. Evidence recovered with `git show 2b5a9f44:…`; exact commit, paths and hashes are in [provenance.json](provenance.json). No historical validation replay was executed.

The requested first evaluation starts1350000041us and the final fold ends3600000000us. Fixed exact HB weights therefore cannot receive availability1350000000us. Every requested fold overlaps their fitting history. No availability was invented; no default `--fit auto` invocation was used to bypass this constraint. A causal baseline needs an explicitly new prefix-fitted HB artifact or a compatible per-fold dual-model fitter. Merely rerunning the exact attachment in reset accounts does not remove coefficient leakage. The original IFJ weight provenance remains separately unresolved.

#### Actual feature and fitting checks

[verification.json](verification.json): 3000 generated sequential inputs compare corrected `_hb` to archived PnL-max `_features` using identical weights; maximum prediction difference0. Inputs include equal timestamps, exact flow windows, missing/market/user flow, book imbalance and midpoint changes. This establishes implementation correspondence on sampled histories, not universal proof or matching market distributions.

[prefix-audit.json](prefix-audit.json): native market-only replay of an actual timestamp-bounded prefix before1350s,491959 observer rows; the normal HB25 adapter admits469502 rows after containing feature information intervals and complete labels. Minimum feature dependency857us; largest label endpoint1349998568us. Target is `mid(t+1.005s)-mid(t+0.005s)`, training mean removed, with intercept. Independent SciPy QR matches NumPy SVD coefficients within5.71e-15. Sequential live `_hb` sees every row; predictions match the independent batch feature matrix on469 eligible sampled rows within4.45e-16. No suffix was replayed.

The resulting [fit.json](fit.json) is a concrete prefix-only research artifact, **not** an economically evaluated strategy, not the attachment's weights, and not an automatic promotion. No market edge is claimed from numerical or synthetic checks. Large arrays remain in ignored `logs/r2-20261107-230400z-hb25-gauntlet-forecast/hb-prefix/`; scripts and source hashes permit reproduction.

#### How the two forecasts interact

The IFJ0.5s forecast shifts passive fair value and has priority in the take decision. HB25 is a separate1s-after-landing forecast with its own flow/midpoint state. It is calculated on every valid callback when enabled, but only acts as an extra take trigger after neither IFJ direction cleared its threshold. HB requires the volatility gate, spread1, and elapsed time since the last midpoint change strictly below100000us. Its threshold is strictly `abs(pred)>0.8`. It takes at the touch. With `HB_AGREE=0`, HB can oppose a weak IFJ prediction. This is a conditional fallback, not an average of forecasts.

Eleven actual public-callback cases pass: both opposed directions; IFJ priority over strong opposite HB; gate off; spread2; exact age boundary versus1us before; exact forecast threshold; HB disabled; agreement rejection for opposite and zero IFJ. Forecasts and final `_take` sink are replaced in these bounded tests; order acceptance/fill lifecycle and actual profitability are not inferred. See exact input/action receipts in `verification.json`.

#### Delivery and scope

Recommended handoff: `fit.json`, `prefix-audit.json`, source-backed `hb25-parent-fit.json`, and the trigger tests. Corrected baseline/candidate run IDs: **none**. Actual new economic variants:0. No full-tape or validation/test replay, no coefficient availability claim, no submission, no promotion. Parent owns catalog/runtime refresh and integration.

Corrected-source IFJ extraction also completed: all25459 feature rows and4892 midpoint changes equal the independently recorded old-source prefix byte-for-value, with HB enabled but orders disabled. Raw OLS on24314 eligible rows still differs from corrected IFJ literals by0.048561363; `ifj-prefix-check.json` carries the receipt. This narrows the historical mismatch to something beyond the currently observed IFJ feature differences; it does not identify its cause.
