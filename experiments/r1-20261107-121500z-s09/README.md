# r1-20261107-121500z-s09 — Poměr objemů na nejlepších cenách

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6-luna · xhigh; Dominik Huml · gpt-6.1-sol · high. Zpětně doplněno v [attribution.json](../attribution.json): Codex delegates recorded in research/round1_execution_20261107/delegations.*.json.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](handoff.json) |
| Měření | [Hotovo](analysis-result.json) |
| Vyhodnocení | [Hotovo](analysis-result.json) |
| Začlenění | [Začleněno](analysis-result.json) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## 1. Hypotéza

Nerovnováha nejlepší fronty předpovídá následující cenu.

Mechanismus: Round 1 campaign S09: Imbalance touch. Mechanism and dependencies: D05, D06. Prior sample conclusions are not transferred.

Kritérium před měřením: Podepsaný pohyb a korelace proti nulové predikci na train časových blocích, s intervaly a počty. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: independent reconstruction / naive zero predictor as appropriate.

DAG: S09; tracking: external_analysis; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

S09.measure uses the frozen [analysis.py](analysis.py) with a small
[D02 adapter](adapt_d02_grid.py). The adapter requires the approved artifact hash,
maps `timestamp_us` → `time_us`, `source_timestamp_us` → `source_time_us`, and
`bid_missing OR ask_missing` → `missing`, then validates every train timestamp,
100 ms grid point and source timestamp before writing canonical NPZ arrays. It
does not change the upstream CSV. [SCHEMA.md](SCHEMA.md) records this field map,
the fixed three blocks and horizons, label purge, missingness and bootstrap.

Verification uses [analysis fixtures](test_analysis.py) and
[synthetic D02 adapter fixtures](test_d02_adapter.py): numeric examples,
side-swap/scale invariance (seed 91, 1000 quantity pairs), causal suffix change,
purge and missing endpoints, independent bootstrap reference, actual analysis
CLI consumption, D02 missing-side mapping, source bounds, hash rejection, and
train-grid coverage rejection. Command:

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
/home/dev/projects/personal/qminers-templated/.venv/bin/python -m unittest discover \
  -s experiments/r1-20261107-121500z-s09 -p 'test_*.py' -v
```

Actual result: **20 tests passed**, Python 3.13.15, NumPy 2.5.4, SciPy 1.18.1,
pandas 3.0.6 and scikit-learn 1.9.1. The synthetic fixtures verify adapter and
analysis behavior. The real measurement used only the approved D02 train grid;
no raw tape, cache, tracker, validation, test, final, submission or network share
was used. Engine/runner settings remain unchanged: 5 ms/FIFO, fees 0, public
depth 20, account `flat-cold-start-market-history-eof-drain-v1`.

## 3. Výsledky a rozhodnutí

The D02 summary and coordinator verification identify the locked dataset, source
commit and verified grid. The CSV SHA-256 matched the recorded value
`6dfc53fa…9b0df81b`. The adapter produced 71,999 epoch-aligned rows from 100,000
through 7,199,900,000 µs, found 7 rows with either side missing, and verified
source timestamps from 96,177 through 7,199,898,995 µs never exceeded their grid
time. The adapted NPZ SHA-256 is
`14e609e42e53a8ee7389129796754b3de240ceee8d537feb66600c2d9f4ed72c`; the
measured implementation commit is `1894f3543781e612945470300ba1b96a7e140f7c`.

All nine train cells have positive signed-target means and positive correlations;
all paired 95% 60-second block-bootstrap intervals are above zero. Each interval
uses 2,000 resamples across 40 occupied bins. `miss` is the count with an invalid
touch feature; `endpoint` is a missing as-of target; the counts can overlap.
Uncovered labels were zero in every cell. Full precision and row definitions are
in [analysis-result.json](analysis-result.json).

| Block | Horizon | Grid | N | Miss | Purged | Endpoint | Signed mean [95% CI] | Pearson r [95% CI] | Zero-predictor MSE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 100 ms | 23,999 | 23,990 | 4 | 1 | 4 | 0.0657 [0.0628, 0.0689] | 0.2967 [0.2869, 0.3066] | 0.0856 |
| 1 | 1 s | 23,999 | 23,981 | 4 | 10 | 4 | 0.1814 [0.1569, 0.2056] | 0.2371 [0.2079, 0.2661] | 0.9118 |
| 1 | 5 s | 23,999 | 23,941 | 4 | 50 | 4 | 0.1573 [0.0966, 0.2228] | 0.0883 [0.0576, 0.1201] | 4.7034 |
| 2 | 100 ms | 24,000 | 23,997 | 1 | 1 | 1 | 0.0668 [0.0637, 0.0702] | 0.3023 [0.2933, 0.3113] | 0.0814 |
| 2 | 1 s | 24,000 | 23,988 | 1 | 10 | 1 | 0.1883 [0.1672, 0.2101] | 0.2510 [0.2284, 0.2740] | 0.8458 |
| 2 | 5 s | 24,000 | 23,948 | 1 | 50 | 1 | 0.1974 [0.1529, 0.2397] | 0.1126 [0.0879, 0.1375] | 4.2433 |
| 3 | 100 ms | 24,000 | 23,995 | 2 | 1 | 2 | 0.0689 [0.0660, 0.0717] | 0.3079 [0.2980, 0.3178] | 0.0862 |
| 3 | 1 s | 24,000 | 23,986 | 2 | 10 | 2 | 0.1791 [0.1592, 0.2004] | 0.2429 [0.2207, 0.2664] | 0.8555 |
| 3 | 5 s | 24,000 | 23,946 | 2 | 50 | 2 | 0.1860 [0.1373, 0.2362] | 0.1140 [0.0865, 0.1416] | 4.2873 |

The zero predictor's signed mean is 0 by definition; its Pearson correlation is
undefined because it has no variance. These are descriptive train results with
overlapping targets, related horizons and unadjusted intervals; they support a
directional association but do not establish independent-sample significance or
a tradable edge. No strategy, PnL, tracker run, validation or test was measured.
S09/S11 comparison remains pending and must recompute both signals on S11's
availability mask rather than compare these separate tables. See
[handoff.measure.json](handoff.measure.json) for commands, hashes, source
provenance and the next test. The next test is that paired S09/S11 analysis on the
common availability mask.
