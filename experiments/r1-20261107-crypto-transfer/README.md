# BTC and ETH transfer stress test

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
| Branch | `experiments/r1-20261107-crypto-transfer` |
| Parent | [Public-market basket](../r1-20261107-174700z-public-market-basket/README.md) |
| Baseline | G, identical dataset and simulator settings |

## Hypothesis

HB5, G, and G-calm will all produce positive penalty-adjusted PnL in both ten-minute BTC/USD and ETH/USD stress windows, despite the different crypto market microstructure, due to their causal inventory-aware market-making rules. This is a transfer stress test, not an unseen competition holdout. There is no retuning. Failure on either window falsifies the stated criterion.

## Mechanism and protocol

Use the unchanged strategy files and native simulator defaults (5 ms latency, 20-tick visible depth, 100/1000 position limits, 10,000 per second position penalty, no fees). Source: public Bitstamp order and trade feeds through Tardis, 2025-06-01 00:01–00:11 UTC, with a snapshot and earlier events used for book initialization. Tick size and lot scaling, reconstruction limits, hashes, and quality measurements will be documented before interpreting outcomes. Position and volume units differ by instrument; PnLs cannot be compared across markets. Approximate reconstruction does not establish real historical execution performance.

## Results

| Market | HB5 PnL | G PnL | G-calm PnL | Penalty | Fills per strategy | Final inventory |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| BTC/USD | [331,020](runs/hb5--btcusd/result.json) | [331,020](runs/g--btcusd/result.json) | [331,020](runs/g-calm--btcusd/result.json) | 0 | 41 | -100 |
| ETH/USD | [36,500](runs/hb5--ethusd/result.json) | [36,500](runs/g--ethusd/result.json) | [36,500](runs/g-calm--ethusd/result.json) | 0 | 13 | -100 |

PnL is simulator ticks × lots, net of the simulator's penalty. With $0.01 price ticks and the chosen lot sizes, the BTC result corresponds to approximately $0.0033102 and ETH to $0.00365, before fees. These are mechanical unit conversions, not an estimate of realizable profit. All three strategies were at absolute inventory 100 for at least 50% of sampled time, and all three produced identical results per market. No policy ranking or causal explanation can be established from these two windows.

Both windows were positive for all three strategies, meeting the narrow arithmetic criterion, but approximate execution and only two related contemporaneous ten-minute windows prevent a claim of generalization. The book was reconstructed from the Bitstamp individual-order stream and a generated snapshot; the tape is an approximation, particularly for queue priority and skipped/rounded events. No-trade price match: BTC 55/59, ETH 59/59; price-and-size match BTC 42/59, ETH 56/59. Source trades represented: BTC 112/119, ETH 42/42. These checks sample the book and do not verify trading fills. The conversion and lot-size limits are described in [the suite documentation](../../tools/backtest_suite.md#bitcoin-and-ether); [validation](validation.json) and [source/tape hashes](data-manifest.json) are retained. No fees were simulated.

Decision: `archive` as a smoke and transfer stress test, with no strategy promotion or submission. Further work requires an execution model and quantity calibration suitable for crypto and independent market periods.

## Progress

| UTC | Attribution | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 | LufyCZ / `gpt-6.1-terra` / `high` | Register two-market comparison | not run |
| 2026-11-07 | LufyCZ / `gpt-6.1-terra` / `high` | Snapshot timing correction, quote validation, six native runs | All six completed; see results |
