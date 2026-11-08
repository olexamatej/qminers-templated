# Yx58 — synthetic-verdict — nepotvrdené

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Stav práce přebíráme z [evidence kampaně](../../research/yx_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | Čeká |
| Měření | Čeká |
| Vyhodnocení | Čeká |
| Začlenění | Čeká |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-204823z-yx58-synthetic-verdict / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Created | 2026-11-07T20:48:23.639021+00:00 |
| Branch | experiments/r2-20261107-204823z-yx2-measurement-contract (shared first-tranche implementation; each family keeps its own immutable identity) |
| Parent / scope | [Campaign contract](../../research/yx_20261107/README.md); HB5/HB8 are controls, independent probe where stated |

## 1. Hypothesis

Investigate synthetic-verdict under the user-supplied Yx campaign.

See the shared campaign contract. This task is planned and has no measured result.

## 2. Mechanism and declared design

Proposed, unverified. Design/implementation and exact screen configuration are not yet frozen. No economic run is authorized by this draft alone; publish a concrete family hypothesis and candidates first.

Main new candidate allocation: 0; controls and stress/crash batches separately budgeted in the existing campaign runtime. Every error and timeout remains evidence. Unsupported metrics are unavailable, never zero. All immutable candidate settings must be published before measurement.

## 3. Actual results

Not run at registration. Decision pending; no family-wide conclusion is implied by one configuration. Source/environment/data/plan hashes and exact fit are owned by runner records. See runtime.json for live workflow state; generated catalog is the only status view.

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-07T20:48:23.639021+00:00 / registration | LufyCZ / gpt-6-astra / xhigh | Reserve user ID and freeze stated scope | not run |

### Partial synthetic verdict

At this checkpoint the six required synthetic questions have these answers:

1. Does existing augmentation improve real OOS? **Unknown**: no fold-local augmentation fit/real score was run.
2. Which transformations should be developed? Mirror/translation pass their current mechanical contracts; duplication-only/reweighting controls and real chronological economics are still required before prioritising them. Volume/path/time changes remain unimplemented here.
3. Can we create replay-compatible alternative tapes? Existing morphed tapes pass native lifecycle fixtures. They reuse historical paths; a new independent queue-reactive generator is not established.
4. Does synthetic ranking predict real robustness? **Unknown**: no matched synthetic-versus-real ranking experiment.
5. Training, testing, both or neither? Mechanical testing is supported by fixtures; economic robustness testing and training benefit remain unconfirmed. This is a limited current scope, not a final F verdict.
6. What must be rejected and why? Treating snapshot rows as an order-ID event tape, concatenating unrelated live books, reusing old labels after time/path changes, and calling transformed R2 data an independent real market violate the checked representation/evaluation contracts. No unmeasured generator is rejected on fictitious PnL.
