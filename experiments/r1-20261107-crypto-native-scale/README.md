# Crypto exchange-scale stress test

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
| Branch | `experiments/r1-20261107-crypto-native-scale` |
| Parent | [Fine-scale crypto transfer](../r1-20261107-crypto-transfer/README.md) |
| Baseline | G, identical market tape, scale and simulator settings |

## Hypothesis

Represent the observed BTC/USD prices in $1 ticks and ETH/USD prices in $0.10 ticks, with lots of 0.0001 BTC and 0.001 ETH respectively. The same 100-lot position then has materially larger crypto exposure, while preserving the observed price grid. Hypothesis: HB5, G, and G-calm all remain positive after this fixed rescaling on both original windows. Compare identical tapes and native simulator settings, without retuning. This is a sensitivity study and does not establish real execution performance or a robust optimal scale.

## Mechanism and protocol

Reconstruct the same public Bitstamp source and 2025-06-01 00:01–00:11 UTC windows, retaining original small-lot/fine-price tapes as a separate reusable option. Larger lots may drop small events and rounded order volume. Do not round off-grid prices silently. Validate source-book quotes, sizes, and trade representation before interpreting trading results. Use unchanged strategy snapshots, 5 ms latency, 20-tick visible depth, +/-100 penalty-free lots, 1000 hard limit and penalty 10,000 simulator units per second, no fees. Changing the tick grid, lot size and penalty unit changes the economic risk and strategy decisions; PnLs across configurations are not directly comparable.

## Results

Not run.

## Progress

| UTC | Attribution | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 | LufyCZ / `gpt-6.1-terra` / `high` | Register exchange-scale replay | not run |
