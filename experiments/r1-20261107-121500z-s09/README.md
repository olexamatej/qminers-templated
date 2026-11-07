# r1-20261107-121500z-s09 — Imbalance touch

## 1. Hypotéza

Nerovnováha nejlepší fronty předpovídá následující cenu.

Mechanismus: Round 1 campaign S09: Imbalance touch. Mechanism and dependencies: D05, D06. Prior sample conclusions are not transferred.

Kritérium před měřením: Podepsaný pohyb a korelace proti nulové predikci na train časových blocích, s intervaly a počty. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: independent reconstruction / naive zero predictor as appropriate.

DAG: S09; tracking: external_analysis; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

S09.prepare implemented only: [analysis.py](analysis.py) provides pure touch-imbalance,
as-of target, per-block summary and paired 60s block-bootstrap functions, with a
CSV/NPZ CLI. [SCHEMA.md](SCHEMA.md) fixes the required fields, adaptable column
mapping, all horizons/blocks, missingness, boundary purge and output schema.
No model, fitted threshold, strategy or engine change. Engine remains 5 ms/FIFO,
fees 0, public depth 20, account flat-cold-start-market-history-eof-drain-v1.

Verification uses [controlled fixtures](test_analysis.py): observable numeric
examples plus side-swap/scale invariance (seed 91, 1000 positive quantity pairs),
causal suffix change, purge and missing endpoints, an independent expanded-cluster
bootstrap oracle, and actual CLI CSV/NPZ consumer checks. Command:

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
/home/dev/projects/personal/qminers-templated/.venv/bin/python -m unittest discover \
  -s experiments/r1-20261107-121500z-s09 -p 'test_*.py' -v
```

Actual prepare result: **14 tests passed**, Python 3.13.15. These fixtures establish
calculation/consumer behavior only. No real tape/cache scan, round-data measurement,
tracker run, validation, final, submission or network sharing occurred.

## 3. Výsledky a rozhodnutí

Economic results: **not run / pending**. No measured signal strength or PnL claim.
Prepare is ready for coordinator review; S09.measure still requires D02's
train-only causal artifact, approved field map, dataset/source provenance and
prefix/suffix-invariance evidence, plus explicit measurement authorization.
See [handoff.json](handoff.json) for source commit, checks and next artifact needs.
First next test: compatibility against D02's final schema on a controlled fixture.
No validation allocation or promotion decision is requested by this phase.
