# BTC and ETH transfer stress test

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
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

Not run.

## Progress

| UTC | Attribution | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 | LufyCZ / `gpt-6.1-terra` / `high` | Register two-market comparison | not run |
