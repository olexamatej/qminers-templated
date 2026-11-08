# r3-20261108-012500z-stale-capacity — Allocate capacity and close stale-quote trades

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

Not run. Decision pending.

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 01:25 | LufyCZ / gpt-6.1-sol / high | Register unchanged detector, reserve opportunity-cost control and isolated complete-trade experiment | Not run |
