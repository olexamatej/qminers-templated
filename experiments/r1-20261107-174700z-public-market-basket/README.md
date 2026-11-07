# Public-market basket: HB5, G and G-calm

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

Native simulator, fresh account per tape; PnL is net of the penalty. Each number links to its result, adjacent provenance and outcome. Cross-instrument PnLs should not be added or ranked.

| Dataset | HB5 PnL (penalty) | G PnL (penalty) | G-calm PnL (penalty) |
| --- | ---: | ---: | ---: |
| brent-active | [-1,574.00 (150.00)](runs/hb5--brent-active/result.json) | [-2,143.28 (252.28)](runs/g--brent-active/result.json) | [-2,143.28 (252.28)](runs/g-calm--brent-active/result.json) |
| brent-quiet | [-186.00 (0.00)](runs/hb5--brent-quiet/result.json) | [-252.00 (0.00)](runs/g--brent-quiet/result.json) | [-224.00 (0.00)](runs/g-calm--brent-quiet/result.json) |
| brent-rebound | [-517.00 (300.00)](runs/hb5--brent-rebound/result.json) | [-464.00 (300.00)](runs/g--brent-rebound/result.json) | [-464.00 (300.00)](runs/g-calm--brent-rebound/result.json) |
| brent-selloff | [-3,084.30 (609.30)](runs/hb5--brent-selloff/result.json) | [-3,598.00 (250.00)](runs/g--brent-selloff/result.json) | [-3,393.00 (150.00)](runs/g-calm--brent-selloff/result.json) |
| es-open | [-3,599.78 (1,055.78)](runs/hb5--es-open/result.json) | [-6,315.74 (1,024.74)](runs/g--es-open/result.json) | [-6,638.74 (1,224.74)](runs/g-calm--es-open/result.json) |
| es-quiet | [-217.00 (0.00)](runs/hb5--es-quiet/result.json) | [-49.00 (0.00)](runs/g--es-quiet/result.json) | [-64.00 (0.00)](runs/g-calm--es-quiet/result.json) |
| es-selloff | [-2,232.00 (0.00)](runs/hb5--es-selloff/result.json) | [-2,310.96 (267.96)](runs/g--es-selloff/result.json) | [-2,286.96 (267.96)](runs/g-calm--es-selloff/result.json) |
| es-uptrend | [-1,392.00 (700.00)](runs/hb5--es-uptrend/result.json) | [-2,826.00 (500.00)](runs/g--es-uptrend/result.json) | [-2,868.00 (500.00)](runs/g-calm--es-uptrend/result.json) |
| nvda-open | [-254,755.61 (22,876.61)](runs/hb5--nvda-open/result.json) | [-257,360.34 (22,726.34)](runs/g--nvda-open/result.json) | [-258,527.33 (23,269.33)](runs/g-calm--nvda-open/result.json) |
| nvda-selloff | [-43,316.63 (4,349.63)](runs/hb5--nvda-selloff/result.json) | [-47,168.01 (5,087.01)](runs/g--nvda-selloff/result.json) | [-46,157.20 (4,846.20)](runs/g-calm--nvda-selloff/result.json) |
| old-sample | [272,607.00 (0.00)](runs/hb5--old-sample/result.json) | [273,555.00 (0.00)](runs/g--old-sample/result.json) | [275,794.00 (0.00)](runs/g-calm--old-sample/result.json) |
| round1-train | [418,576.30 (534.70)](runs/hb5--round1-train/result.json) | [400,090.30 (634.70)](runs/g--round1-train/result.json) | [397,645.70 (524.30)](runs/g-calm--round1-train/result.json) |

The fixed hypothesis required positive PnL on six of ten public windows for each candidate. The observed counts were hb5: 0/10, g: 0/10, g-calm: 0/10. Public replay converts source fills into IOCs, modifies queue priority on reinsert, and does not reproduce historical execution exactly. Results are exploratory stress evidence rather than a transferable profitability estimate. Round 1 training was run on a byte-preserving prefix ending before 7200 seconds; validation and test were not rerun. The old sample is the already-explored `dd4e00…` dataset. No strategy was tuned, promoted or submitted.

Decision: archive the fixed comparison. See [dataset hashes](datasets.json) and individual run provenance for reproducibility.

## Progress

| UTC | Attribution | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 | LufyCZ / `gpt-6.1-terra` / `high` | Register fixed basket and comparison before measuring | not run |
| 2026-11-07 | LufyCZ / `gpt-6.1-terra` / `high` | 36 native backtests, no retuning | See results and per-run outcomes above |
