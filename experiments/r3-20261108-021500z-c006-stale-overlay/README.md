# r3-20261108-021500z-c006-stale-overlay — Add stale-liquidity trades to C006

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T021805714809Z-ad8f325ce98f](../runs/20261108T021805714809Z-ad8f325ce98f/outcome.json) | r3-c006-stale-disabled | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 221018 | 9212 | 665.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44203.5 | 5893.8 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27643.53; F2: 44552.0; F3: 74093.0; F4: 28172.03; F5: 46557.0 |
| [20261108T021806217661Z-09e769a00a81](../runs/20261108T021806217661Z-09e769a00a81/outcome.json) | r3-c006-stale-timed | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 221128 | 9212 | 665.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44225.5 | 5896.74 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27770.53; F2: 45653.0; F3: 73223.0; F4: 27872.03; F5: 46609.0 |
| [20261108T021806427675Z-ff08b2c6d33e](../runs/20261108T021806427675Z-ff08b2c6d33e/outcome.json) | r3-c006-stale-mirror | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 181138 | 9212 | 665.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 36227.5 | 4830.34 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 25555.53; F2: 37992.0; F3: 58828.0; F4: 23734.03; F5: 35028.0 |
| [20261108T021806499548Z-29b75ad57e71](../runs/20261108T021806499548Z-29b75ad57e71/outcome.json) | r3-c006-stale-baseline | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 221018 | 9212 | 665.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44203.5 | 5893.8 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27643.53; F2: 44552.0; F3: 74093.0; F4: 28172.03; F5: 46557.0 |
| [20261108T021806502967Z-4d0b34974963](../runs/20261108T021806502967Z-4d0b34974963/outcome.json) | r3-c006-stale-parent-exits | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 221381 | 9212 | 665.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44276.1 | 5903.48 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27770.53; F2: 45653.0; F3: 73472.0; F4: 27872.03; F5: 46613.0 |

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

**Archive the combined trading overlay; keep it disabled by default.** All five preregistered native runs completed; no reruns, grid widening, validation or test access. The primary timed overlay adds only **110 (+0.0498%)**, below the fixed 2% gate (4420.35). It wins 3/5 paired folds and beats the mirror, while penalty and sampled maximum fold drawdown are unchanged.

| Policy | Net PnL | Delta vs C006 | Paired wins | Penalty | Max sampled fold DD | Volume |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Exact C006 | 221017.56 | 0 | — | 665.44 | 9212 | 365262 |
| Overlay disabled | 221017.56 | 0 | 0/5 | 665.44 | 9212 | 365262 |
| Aged + timed exit (primary) | 221127.56 | +110 | 3/5 | 665.44 | 9212 | 365932 |
| Aged + C006 exits only (ablation) | 221380.56 | +363 | 3/5 | 665.44 | 9212 | 365768 |
| Mirrored + timed exit | 181137.56 | -39880 | 0/5 | 665.44 | 9212 | 393741 |

Primary fold deltas: **+127, +1101, -870, -300, +52**. Parent-exit ablation deltas: +127, +1101, -621, -300, +56. The ablation is diagnostic, not a replacement selected after the primary failed. Its +0.1642% also falls below the declared gain threshold.

The primary sends 59 stale IOCs for 1111 requested and 1079 filled lots. Of those fills, **806 close existing opposite inventory** and only **273 open packet inventory**. C006 closes 191 of those opening lots; five timeout IOCs close the remaining 82. Eighteen opening packets retire, with zero stale packet lots left at every fold EOF. Actual account EOF inventory remains -100, +26, +100, +100, +100, identical to baseline; these are separate reset accounts, not one net position.

There are 47826 signal-bearing callbacks and 45245 capacity-wait callbacks (94.6%); callbacks are repeated observations, not distinct trade opportunities. This is observed capacity scarcity, not proof that reserving capacity would help. The earlier reserve test hurt profit. Stale-entry filled-lot 1s midpoint markout is +0.6057 ticks/lot (1079 lots), versus -3.5810 for mirrored entries (17261 marked lots). Positive markout does not imply the standalone 11898 is additive: changed inventory, parent fills and queues determine the combined counterfactual.

The fresh exact source reproduces the known C006 221017.56 PnL. All five folds of disabled overlay reproduce complete economic metrics, curve hashes, ordered actions and private-event digests exactly. [audit.py](audit.py) verifies captured source/output hashes, native backend, train bounds, execution attribution residual below 1e-6 and the fixed screen. [summary.json](summary.json) preserves run IDs, all fold metrics/stats, purpose groups and per-fold deltas. Each *-comparison.json contains the runner's accepted compatibility checks.

No refit occurred. C006 FV and DMR literals were inherited from their R3 prefix fits ending before 1350s; HB forecast coefficients are inherited from the parent. The runner's fixed-literal availability marker is 1us for these five runs, while the actual historical R3 fit interval remains [0,1350)s, before the first score at 1350000684us. This marker does not claim that prefix-fitted coefficients existed at 1us or authorize earlier scoring. No labels or fitted transforms were created here.

The implementation remains one independent file, [strategy.py](strategy.py), with SP_ENABLED=0 by default. SP_ENABLED=1 enables the measured timed integration; SP_EXIT=0 selects the measured parent-exit ablation; SP_REVERSE=1 is only its negative control. Active C006 source and registry are unchanged. These are public, repeatedly explored train results with shared-inventory attribution and inherited parent latency/oversubscription risks; sampled drawdown is not a full event-level bound. No private robustness or identified-counterparty claim.

Focused checks cover both signs, partial opening fills and clock start, reducing/opening split, pending sends/cancels, base fill netting, timeout reservation, residual IOC retry, single inventory bookkeeping, frozen detector AST identity, parent-first priority, native 5ms round trip and full disabled trace parity. Catalog views are regenerated after the runs.

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 02:15 | LufyCZ / gpt-6.1-sol / high | Register spare-capacity integration and fixed five-setting comparison | Not run |

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 02:23 | LufyCZ / gpt-6.1-sol / high | Five preregistered combined-account runs and paired comparisons | Primary +110 (+0.0498%), 3/5 wins; ablation +363; mirror -39880; failed gain gate, archive trading overlay |
