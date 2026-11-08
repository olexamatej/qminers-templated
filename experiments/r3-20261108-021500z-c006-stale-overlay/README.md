# r3-20261108-021500z-c006-stale-overlay — Add stale-liquidity trades to C006

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| Member / exact model / effort | LufyCZ / gpt-6.1-sol / high (session detected) |
| Branch | experiments/r3-20261108-021500z-c006-stale-overlay |
| Baseline | [current C006](../../strategies/hybrid_mm_r3_regime_fv_dmr.py), SHA256 daf1eb821594fc10f7b3f60cc5ff218de4be8df4359ae8acfec5ca8995e4ec55; prior run [20261108T012151773227Z-f1053e496927](../runs/20261108T012151773227Z-f1053e496927/outcome.json) |
| Signal parent | [frozen standalone](../r3-20261108-013500z-stale-passive-exit/frozen/stale_round_trip.py); SHA256 6a26d5a65565ed17eb980e1c8b68d04837360cc19215fdb99bd7db8898552a79 |
| Data | R3 1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15 locked train only [1095,3600000000) us |

## 1. Hypothesis

The frozen aged-liquidity detector adds net PnL to current best C006 when consuming only spare capacity after parent actions.

Five fixed native expanding-WF train runs: exact C006, disabled overlay, aged timed exit, aged parent exits only, mirrored timed exit. No sweep. Primary timed policy needs >=2% net PnL gain, >=3/5 positive paired folds, penalty and sampled maximum fold drawdown no greater than fresh C006, and greater PnL than mirror. Disabled must match all economic metrics, curves and action/private digests. Parent-exit ablation is diagnostic; no alternate selection after failure.

Prior standalone PnL 11898 is not additive evidence: reserving 25 lots permanently hurt joint6 by 10827. C006 already uses fresh-price FV and deep-insert residuals, so duplication/capacity displacement may eliminate the gain. This is a new combined-account integration, not a new age/horizon/size grid. Existing public development exposure is acknowledged; no new validation, final or full-tape access.

Use the default five expanding folds, initial fraction .375, exact identical reset accounts, prefix-reconstructed market and cold strategy/detector/packet state. Fixed inherited coefficients, no fit or new labels; model availability 1us. Score [1350000684,3600000000) us across five folds. Detector features are causal snapshots only, rolling fresh inserts 100ms, minimum 2 inserts each side, continuously visible age >=100ms on >=50% touch lots, warmup200ms, spread<=4 ticks, fair edge>=1 tick. IOC cap25, no slip, shared take cooldown50ms; first actual opening fill starts 1s deadline. All engine delays5ms, +/-100 penalty-free band, hard potential cap1000. No claim to identify a named participant.

## 2. What changes and how

Same causal fresh-insert fair and aged-touch gate, at most 25 IOC lots, no reservation or cancellation of parent quotes. Shared inventory and order ledger; stale opening fills have a 1s deadline, and parent opposite fills retire stale inventory first. Reducing entries create no opening packet. One packet at a time; pending cancels reserve capacity.

Scope: one independent copied C006 strategy with optional constructor flags, exact frozen detector reused, purpose tags12/13, existing public/private callbacks, parameter configs, execution observer mapping, and focused synthetic/native tests. Existing C006 source/registry remain the baseline until a demonstrated contribution. No dependencies or new global risk manager.

Parent actions run first on every snapshot; pending orders including cancel-in-flight consume entry capacity. Stale entries may close existing opposite inventory; only the actually opening portion gets a packet deadline. Parent opposite fills retire opening packet lots first. Timeout IOC quantity is capped by remaining packet inventory and actual same-sign account inventory minus every pending opposite-side order, so it cannot intentionally cross flat or duplicate an existing close. An in-flight IOC cannot be revoked instantaneously; existing parent cancellation/latency risks remain measurable. New packet entries wait until stale orders terminate. Parent quotes may use released exposure as normal; no permanent reservation.

The parent-exits-only ablation uses identical entries and shared accounting but sends no timeout IOC. The mirror reflects fair value around the current midpoint. Read-only execution observers attribute purposes and markouts, never feed future prices into policy. Compare account PnL directly; purpose terminal marks are descriptive, not additive counterfactual contributions.

## 3. Results

Not run. Decision pending. Fixed budget: five economic settings; a failed technical run may be rerun with its original failed record retained. No post-result grid widening.

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 02:15 | LufyCZ / gpt-6.1-sol / high | Register spare-capacity integration and fixed five-setting comparison | Not run |
