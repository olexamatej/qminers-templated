# r3-20261108-012500z-stale-capacity — Allocate capacity and close stale-quote trades

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T012836201195Z-4058bf017b12](../runs/20261108T012836201195Z-4058bf017b12/outcome.json) | r3-stale-capacity-disabled | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 165511 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33102.2 | 4413.63 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14569.0; F2: 33757.0; F3: 62255.0; F4: 17943.0; F5: 36987.0 |
| [20261108T012836355105Z-9c376c6541d9](../runs/20261108T012836355105Z-9c376c6541d9/outcome.json) | r3-stale-capacity-old-aged | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 165511 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33102.2 | 4413.63 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14569.0; F2: 33757.0; F3: 62255.0; F4: 17943.0; F5: 36987.0 |
| [20261108T012836563349Z-c1b94c3f3302](../runs/20261108T012836563349Z-c1b94c3f3302/outcome.json) | r3-stale-capacity-reserve-only | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 121334 | 8054 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 24266.8 | 3235.57 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11128.0; F2: 26922.0; F3: 40281.0; F4: 15187.0; F5: 27816.0 |
| [20261108T012836827210Z-0ee2d78795b0](../runs/20261108T012836827210Z-0ee2d78795b0/outcome.json) | r3-stale-capacity-reserve-mirror | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 102931 | 8251 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 20586.2 | 2744.83 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 9732.0; F2: 24632.0; F3: 32243.0; F4: 12569.0; F5: 23755.0 |
| [20261108T012836840140Z-e481fcac2481](../runs/20261108T012836840140Z-e481fcac2481/outcome.json) | r3-stale-capacity-reserve-aged | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 154763 | 7847 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 30952.6 | 4127.01 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11750.0; F2: 32036.0; F3: 54732.0; F4: 18740.0; F5: 37505.0 |
| [20261108T012837644496Z-0c3b3fcafe09](../runs/20261108T012837644496Z-0c3b3fcafe09/outcome.json) | r3-stale-capacity-isolated-mirror | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | -22859 | 9604 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -4571.8 | -609.574 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: -993.0; F2: -3043.0; F3: -9529.0; F4: -3296.0; F5: -5998.0 |
| [20261108T012837650505Z-35bcdd712531](../runs/20261108T012837650505Z-35bcdd712531/outcome.json) | r3-stale-capacity-joint6 | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 165590 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33118 | 4415.73 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14569.0; F2: 33737.0; F3: 62276.0; F4: 17996.0; F5: 37012.0 |
| [20261108T012837837024Z-6bd942fe1ec6](../runs/20261108T012837837024Z-6bd942fe1ec6/outcome.json) | r3-stale-capacity-isolated-flat | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 0 | 0 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 0 | 0 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 0.0; F2: 0.0; F3: 0.0; F4: 0.0; F5: 0.0 |
| [20261108T012837874600Z-49eff28b8bdf](../runs/20261108T012837874600Z-49eff28b8bdf/outcome.json) | r3-stale-capacity-isolated-aged | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 11898 | 1118 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2379.6 | 317.28 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 37.0; F2: 1525.0; F3: 7028.0; F4: 1113.0; F5: 2195.0 |
| [20261108T014516029631Z-571b351b18f9](../runs/20261108T014516029631Z-571b351b18f9/outcome.json) | r3-stale-round-trip-frozen | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 11898 | 1118 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2379.6 | 317.28 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 37.0; F2: 1525.0; F3: 7028.0; F4: 1113.0; F5: 2195.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| Member / model / effort | LufyCZ / gpt-6.1-sol / high (session detected) |
| Round / branch | 3 / `experiments/r3-20261108-012500z-stale-capacity` |
| Parent | [aged detector run](../runs/20261108T011532603514Z-c0eecd71018e/request.json), [prior screen](../r3-20261108-011000z-stale-liquidity/README.md) |
| Baseline | Byte-preserved joint6 and old-aged sources from the prior screen; fresh identical-plan replays |
| Code | joint6.py, baseline.py (old-aged), augmented strategy.py |
| Source / data | [R3 locked manifest](../datasets/1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15.json), [workflow](../WORKFLOW.cs.md), [priorities](../FUTURE_STRATEGIES.md) |

## 1. Hypothesis

The existing aged-touch detector may have useful execution value that the incumbent's inventory allocation and exits do not realize. The previous screen found 607 executed lots with +0.507 ticks/lot one-second midpoint markout, but total-strategy PnL fell 79; 45,908 repeated callbacks reached capacity waits. This motivates a **new execution hypothesis**, not a widened age/price grid.

Keep the exact detector: two fresh inserts per side in 100ms, midpoint of their median bid/ask prices, >=1 tick estimated edge, >=50% touch lots continuously visible for >=100ms, 200ms warm-up, <=4-tick spread, 50ms entry cooldown, <=25 IOC lots, no slippage. Anonymous order IDs only distinguish insertion from old-depth reveals; no identified-bot claim.

Fixed budget: **nine** native five-fold expanding train-only evaluations, initial fraction .375, fixed inherited weights with model availability 1us:

1. Exact joint6 reference.
2. Exact old-aged reference.
3. Augmented disabled allocation/isolated modes; must exactly reproduce old-aged.
4. Reserve-only: stale detector disabled, ordinary inventory capacity limited to 75.
5. Reserve-aged: same ordinary limit 75, stale takes can use the 100-lot band.
6. Reserve-mirrored: same reserve and mirrored fresh-center direction.
7. Isolated-aged: parent trading disabled; only one stale packet <=25 lots; exit at current opposite touch after one second from first fill.
8. Isolated-mirrored: same complete trade lifecycle, reversed fresh-center direction.
9. Isolated-flat: same isolated lifecycle, entries disabled; no trades/PnL.

No parameter sweeps, age/window/edge changes, horizon search or adaptive expansion under this ID. The allocation test must gain >=2% over fresh joint6, improve >=3/5 paired folds, beat reserve-only and reserve-mirrored, and not increase penalty or maximum sampled fold drawdown. The isolated test must have >=500 total net PnL and >=500 completed-packet realized cash, >=3/5 positive folds, zero penalty, max sampled fold drawdown <=1000, and outperform mirrored/flat. Isolated success is not proof that adding it to the incumbent improves combined-account PnL.

Use only current R3 train [1095,3600000000)us. Cold detector/account/packet state per fold, market/FIFO reconstructed from prefix; no fitting or random splits. The shared docs now record another session's authorized joint6 full replay: validation/test are already exposed at team level, but this experiment does not inspect or use those outcomes and does not open further confirmations. Prior train and historical reports are exposed development evidence.

## 2. Proposed execution and checks

Reserve 25 lots from ordinary passive/forecast/jump capacity without changing the 100-lot emergency-unwind band. Reserve-mode sizing counts canceling orders until private confirmation, including those canceled during the current callback. Stale entries also reserve all same-side remaining quantities; ordinary reductions and private fill accounting remain intact. Reserve-only is essential: a gain from lower ordinary risk alone is not attributed to stale liquidity.

Isolated mode disables every inherited trading branch, permits no concurrent entry packet, starts its deadline at the first actual fill, and sends reduce-only IOC exits at the opposite touch after 1s plus actual callback scheduling and 5ms latency. Retry partially filled exits only after private completion/cancellation; no overlap or sign flip. Each complete flat-to-flat packet has explicit cash accounting. A final open packet is reported separately and included in simulator terminal sweep valuation, never called a completed realized round trip.

Tests cover reserve sizing including pending cancels, zero-reserve disabled parity, one-packet state, fill-triggered deadline, multi-match fills, exit partial/cancel retry, stop at flat, and native entry/exit activation timestamps. Capture compact purpose diagnostics and ordered execution traces, plus original sources and all outcomes. No competition submission. Promotion requires the declared evidence; retain failures on main.

## 3. Results

The isolated complete-trade strategy earned **11898 net PnL**, with positive results in all five folds and zero penalty. It still misses the preregistered risk gate: sampled fold drawdown is **1118**, above 1000. This is a measured development candidate; no incumbent promotion.

| Policy | Net PnL | Penalty | Max sampled fold DD |
| --- | ---: | ---: | ---: |
| joint6 | 165590 | 500 | 6598 |
| old-aged / disabled allocation | 165511 | 500 | 6598 |
| reserve-only | 121334 | 0 | 8054 |
| reserve-aged | 154763 | 0 | 7847 |
| reserve-mirrored | 102931 | 0 | 8251 |
| isolated-aged | **11898** | **0** | **1118** |
| isolated-mirrored | -22859 | 0 | 9604 |
| isolated-flat | 0 | 0 | 0 |

Static reserve-aged adds 33429 over reserve-only but remains **10827 below joint6**. Its opportunity cost is too high. Do not describe isolated-account profits as additive to the incumbent.

Isolated-aged fold PnLs are **37, 1525, 7028, 1113, 2195**. Its **540 completed packets realize 11940 cash**, using actual entry/exit prices and both 5ms delays. There were 559 entry submissions requesting 12452 lots, with total matched volume across both legs 24100. Folds 1 and 2 end at inventories -25 and +25; each is valued separately against its terminal book. Open-packet cash/inventory are in summary.json. Netting across those reset accounts would be wrong. The largest fold contributes 59% of PnL; this is not independent confirmation.

[summary.json](summary.json) retains all nine original run IDs, per-fold metrics and packet ledgers, exact sources/output hashes, native/train scope, disabled curve and action/private-event parity, and both failed screen decisions. [summarize.py](summarize.py) verifies those records. Fresh references reproduce 165590 and 165511 exactly.

Twenty-three checks pass, including native disabled parity and a complete 25-lot round trip entering at 205000us and exiting at 1210000us, paying a one-tick spread for -25 PnL. Tests cover pending cancels, remaining-inventory exit retries, single-packet state and fill-triggered timing.

Registered configs have prefix r3-stale-capacity- and suffix joint6, old-aged, disabled, reserve-only, reserve-aged, reserve-mirror, isolated-aged, isolated-mirror or isolated-flat. All used the default five expanding folds with fixed inherited weights, model availability 1us, execution observation and one fold worker. Original command/source/outcome/metadata and purpose sidecars remain in their runner records.

Decision: archive static allocation; retain isolated-aged for a separately registered exit-risk experiment. No active strategy, submission or additional validation/test access.

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 01:34 | LufyCZ / gpt-6.1-sol / high | Nine native evaluations, source/fold/packet audit | Isolated +11898, 5/5 positive, penalty 0; DD1118 misses budget. Static reserve -10827 vs joint6. |

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 01:25 | LufyCZ / gpt-6.1-sol / high | Register unchanged detector, reserve opportunity-cost control and isolated complete-trade experiment | Not run |

Packaging follow-up: the same isolated IOC policy was exported with isolated mode as its constructor default and replayed solely for exact source-packaging parity. See [frozen export and parity](../r3-20261108-013500z-stale-passive-exit/README.md). This adds one technical reproduction to the nine planned settings, without a new economic configuration or changed risk gate.
