# Public-market basket: HB5, G and G-calm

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
| Experiment | r1-20261107-174700z-public-market-basket |
| Attribution | LufyCZ / `gpt-6.1-terra` / `high` |
| Branch | `experiments/r1-20261107-174700z-public-market-basket` |
| Parents | [HB5 promotion](../r1-20261107-164500z-hb5-promotion/README.md), [G](../r1-20261107-151500z-take-replace/README.md), [G-calm](../r1-20261107-164500z-take-replace-pareto/README.md) |
| Baseline | G, identical market tape and simulator settings |

## Hypothesis

The three leading recorded Round 1 policies (HB5, G and G-calm) will retain positive PnL on at least 6 of 10 public-market windows each, because their liquidity-provision and inventory controls can operate in distinct markets. Compare each to G on identical windows; this is a transfer stress test, not a significance test. These policies were selected using exposed Round 1 results; G-calm is a lower-risk variant, and no tuning will be performed here.

## Mechanism and protocol

All three use order-book and flow features, a short-horizon forecast and passive quoting; G and G-calm also use spread-one IOC take-replace, with different gates, and HB5 adds causal online calibration. Exact unmodified candidate snapshots and hashes will be recorded per run. Each tape starts with a fresh strategy and account, with native simulator defaults: 20 ticks public depth, 5 ms latency, +/-100 penalty-free lots, 1000 hard limit, 10000 penalty/second, no fees. Public tapes contain reconstructed opening books and have documented queue and fill fidelity limitations. Raw cross-instrument PnL is not comparable. The ten windows come from only three market-days.

Datasets: ten public-market tapes described in `tools/backtest_suite.md`; historical `data/sample_v2.csv` if it matches the registered old data; Round 1 train only, preserving the locked reserve and validation budget. Round 1 and old sample have prior team exposure. No claim of an untouched holdout. Empty or failed runs will be reported as such.

## Results

Not run. No promotion or submission requested.

## Progress

| UTC | Attribution | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 | LufyCZ / `gpt-6.1-terra` / `high` | Register fixed basket and comparison before measuring | not run |
