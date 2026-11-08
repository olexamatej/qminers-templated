# IFJ causal prefix-fit adapter (bounded infrastructure)

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Dominik Huml / gpt-6.1-sol / high. Parent: IFJ insert-fair strategy and information-first evidence. Explicit user assignment: implement genuine expanding-prefix IFJ fitting; no RLS, IOC experiments, passive-queue research or full API work.

## Hypothesis and pre-measurement contract

The fixed submitted IFJ coefficients were fitted once on [0,1350)s. A genuine per-fold prefix refit is a distinct, currently unmeasured alternative. The control is the exact frozen `submission/ifj_submit_r2.py`, SHA-256 `e5e5fe0247820c6b0b024f9adc86bbb18ed76bf516287ef3b1188d7001ef058b`, reported IFJ WF171682 with s5 parity (not the older HB5/VOL reference). No claim of economic improvement is made by implementing an adapter.

Only the current five expanding folds inside R2 train `[67,3600000000)`us, initial fraction .375, account resets and existing execution settings are supported. New economics must run on the authorized remote service after the deployed evaluator actually supports this recipe; never bake future-fold fitted coefficients into an uploaded file. Full replay is currently deferred by the latest user instruction.

Original fitter target is **mid(t+500000)-recorded_mid(t)** with raw-unit OLS, appended intercept, no target demeaning, and the original absolute 60s warm-up. README's t+5ms description differs from implementation; a landing-adjusted label is a separately registered future ablation, not part of this v1. Information_start is extraction prefix start because insertion EWMAs retain full history. Labels and actual feature intervals must be strictly inside each fold's training interval.

## Implementation and verification plan

Use the captured source's own record-only callback; preserve its 15-feature order and reject unverified feature/callback mutations. Do not import the changed live FSET2 source or depend on the archive file at runtime. Keep the markerless exact control on its intentional fixed path. The refit upload adds only `FIT_RECIPE='ifj-ols-v1'` metadata; auto-selection then performs true server-side fitting. Unsupported marked/explicit contracts fail rather than falling back to fixed.

Feature verification: L0 source/CLI/evaluator examples plus L1 metamorphic checks for prefix extension and future-row perturbation. Required evidence: no-order synthetic replay matches original recorded features; actual duplicate callback order/last-valid-label handling; exact purge/embargo boundaries; coefficients equal an independent plain OLS calculation; changing future rows cannot change earlier fold fits; cache key includes captured source/params/seed/label contract. Scoring keeps the existing fresh strategy state and explicitly records the training/scoring initialization difference.

## Results

Implementation and local verification are complete. No new economic replay, full replay, validation/test or submission. Server availability is **unverified and treated as unavailable** until actual deployed evaluator and worker fit receipts establish support. No forward-fit PnL exists yet.

The fixed control's historical reported WF171682 and full469088 are separate historical measurements; the forthcoming refit candidate's WF and full PnL are both unavailable. A fold sum will never be called full-tape PnL.


### Actual implementation and verification

`experiment_tools/ifj.py` implements source recording, causal labels, per-prefix plain OLS and weight application. CLI and evaluator select it explicitly or through the refit file's literal class marker. The exact markerless control stays fixed. All 15 strategy-method ASTs, module globals, base class and feature parameters are checked for the initially supported source. Policy constants are allowed; method rewrites and FSET2 require separate verification. The HB8-only forecast observer is rejected for IFJ before run allocation.

[Prepared source identities](source-contract.json): control SHA `e5e5fe0247820c6b0b024f9adc86bbb18ed76bf516287ef3b1188d7001ef058b`; refit SHA `00b7a195c8dc6da7ac2ebc6c57d8cf318a1899de53d9a8cd4a453f292c95e4d6`. The refit file differs only by class metadata; original coefficient literals and policy are retained. [Deployment handoff](../../archive/round2/research/r2_ifj_prefix_fit_20261107/DEPLOYMENT.md). Candidate configs capture the local runner snapshot; recapture them normally if runner sources change before measuring.

Actual checks (all synthetic, no R2 economics):

| Check | Actual result |
| --- | --- |
| `test_ifj_fit.py` | 8/8 PASS with native available; 8/8 PASS under `QMINERS_PYTHON=1`. Synthetic no-order feature and label arrays also match across both engines. |
| `test_evaluation.py` | 23/23 PASS. The IFJ test runs all five real worker fits from captured source, checks increasing prefix row counts and source-sensitive cache keys. |
| `test_hb8_fit.py` | 5/5 PASS. |
| `test_experiment_cache.py` | 6/6 PASS after aligning an old manually constructed fixture with the existing required `requested_spec` field. Production worker behavior was not weakened. |
| `test_experiment_catalog.py` | 12/12 PASS. |
| `test_upload_runner.py` | 4/4 PASS outside the socket-restricted sandbox; only its local synthetic HTTP harness ran. |

The L1 future-perturbation check uses seed 271828 and 20 generated prefix cutoffs; rows outside the fold cannot change earlier fitted coefficients/intercept or the mask. Source parity, rightmost duplicate endpoints, unchanged-mid label availability, strict boundary purge and raw OLS intercept are checked separately. `uv run --extra native python build_native.py` succeeded; native backend assertion passed. Reproducible commands are the normal project unittest discovery commands for the files above.

The gpt-6.1-sol/high acceptance audit found a marker bug: annotated `FIT_RECIPE: str = ...` had silently fallen through to fixed. A regression failed before the fix; unsupported declaration forms now fail explicitly before fallback. The audit also identified the pre-existing cache fixture gap described above. Both findings are resolved. No cross-model review claim is made.

`--plan-only` confirms the unchanged five train windows. Registered control and refit candidates exist, but there are no economic run records for them. Actual deployed support must be checked independently; a normal expanding `/health` or a fixed-result summary does not prove IFJ refitting. Read original per-fold `fit.json` mode/interval/source receipts before any PnL interpretation.

Decision: infrastructure ready; economics pending verified server deployment and an exact IFJ control pair. The original t-origin label is preserved; t+5ms is a future separate ablation. Full API work, old HB5/TSL0/K1/VOL21/placebo directions, RLS, IOC and passive-queue changes are excluded from this scope.


### Integration checkpoint

The completed implementation is `c36df4c9`; its source and all prior research history are preserved. Merging concurrent main updates retained HB8 winsor and YX fit recipes alongside IFJ. The merged evaluator suite passed **24/24**, IFJ **8/8**, and cache **6/6**. Latest local configs are `...-control-v2.json` and `...-refit-v2.json`; v1 snapshots remain discoverable but predate those framework updates. Both v2 bundles were checked against actual captured source hashes. Server deployment is still unverified and no R2 economic jobs were launched.
