# IFJ causal prefix-fit adapter (bounded infrastructure)

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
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

Infrastructure design in progress. No new economic replay, full replay, validation/test or submission. Server availability: **unavailable/not deployed** until checked from actual worker request/fit receipts. No forward-fit PnL exists yet.

The fixed control's historical reported WF171682 and full469088 are separate historical measurements; the forthcoming refit candidate's WF and full PnL are both unavailable. A fold sum will never be called full-tape PnL.
