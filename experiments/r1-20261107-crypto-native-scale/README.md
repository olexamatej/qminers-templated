# Crypto exchange-scale stress test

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
| Attribution | LufyCZ / `gpt-6.1-terra` / `high` |
| Branch | `experiments/r1-20261107-crypto-native-scale` |
| Parent | [Fine-scale crypto transfer](../r1-20261107-crypto-transfer/README.md) |
| Baseline | G, identical market tape, scale and simulator settings |

## Hypothesis

Represent the observed BTC/USD prices in $1 ticks and ETH/USD prices in $0.10 ticks, with lots of 0.0001 BTC and 0.001 ETH respectively. The same 100-lot position then has materially larger crypto exposure, while preserving the observed price grid. Hypothesis: HB5, G, and G-calm all remain positive after this fixed rescaling on both original windows. Compare identical tapes and native simulator settings, without retuning. This is a sensitivity study and does not establish real execution performance or a robust optimal scale.

## Mechanism and protocol

Reconstruct the same public Bitstamp source and 2025-06-01 00:01–00:11 UTC windows, retaining original small-lot/fine-price tapes as a separate reusable option. Larger lots may drop small events and rounded order volume. Do not round off-grid prices silently. Validate source-book quotes, sizes, and trade representation before interpreting trading results. Use unchanged strategy snapshots, 5 ms latency, 20-tick visible depth, +/-100 penalty-free lots, 1000 hard limit and penalty 10,000 simulator units per second, no fees. Changing the tick grid, lot size and penalty unit changes the economic risk and strategy decisions; PnLs across configurations are not directly comparable.

## Results

Simulator PnL is ticks × lots, net of penalty. At both chosen scales one PnL unit is $0.0001; dollar figures are before fees and reflect this simulation's accounting, not realizable execution.

| Window | Strategy | PnL (simulator units) | Approx. USD | Penalty | Fills | Final inventory |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| BTC/USD | [HB5](runs/hb5--btcusd/result.json) | -8,060.00 | -0.8060 | 0 | 62 | +100 |
| BTC/USD | [G](runs/g--btcusd/result.json) | -11,919.53 | -1.191953 | 248.53 | 73 | +100 |
| BTC/USD | [G-calm](runs/g-calm--btcusd/result.json) | -11,997.00 | -1.1997 | 0 | 68 | +100 |
| ETH/USD | [HB5](runs/hb5--ethusd/result.json) | -5,742.00 | -0.5742 | 0 | 23 | -100 |
| ETH/USD | [G](runs/g--ethusd/result.json) | -5,742.00 | -0.5742 | 0 | 23 | -100 |
| ETH/USD | [G-calm](runs/g-calm--ethusd/result.json) | -5,742.00 | -0.5742 | 0 | 23 | -100 |

All runs completed, and all six were negative: the predeclared positivity criterion failed. BTC policies differed while ETH results were identical; neither observation explains a mechanism or establishes a robust ranking. All runs had absolute inventory of 100 for at least half of the sampled time. The fixed strategy constants and the 20-tick visible depth now describe different economic distances than under the [fine-scale parent](../r1-20261107-crypto-transfer/README.md), and the lot size changes displayed volume and the cash value of penalties. Thus, the sign change is not merely a unit conversion; no causal attribution to one scaling choice is possible from this comparison.

Source/converted-data hashes and units: [manifest](data-manifest.json). Source-to-replay checks: [validation](validation.json). Both best prices matched 55/59 BTC and 59/59 ETH checkpoints; both best prices and sizes matched 42/59 and 56/59. BTC represented 110 of 119 source trades (7 unknown makers, 2 below one lot); ETH represented all 42. These are sampled book checks; queue priority and strategy fills remain approximate. Two contemporaneous windows and no fee model do not establish live performance. The inputs, rebuild command and conversion caveats are in [the suite documentation](../../tools/backtest_suite.md#crypto-at-observed-price-increments).

Decision: `archive`, with no promotion or submission. Independent windows and credible crypto execution/fee models are needed before drawing trading conclusions.

## Progress

| UTC | Attribution | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 | LufyCZ / `gpt-6.1-terra` / `high` | Register exchange-scale replay | not run |
| 2026-11-07 | LufyCZ / `gpt-6.1-terra` / `high` | Exchange-scale conversion, validation, six native runs | All six negative; see results |
