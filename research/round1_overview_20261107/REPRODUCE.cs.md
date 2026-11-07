# Reprodukce přehledu Round 1

Všechna měření pouze TRAIN. Nespouštět starý celosouborový `recheck.py` na Round 1.
Použij existující Python 3.13 prostředí; během běžící kampaně nevolej `uv sync` na sdílené venv.

Aktuální výstupy vznikly na větvi `experiments/r1-20261107-122600z-overview-splits`, analytický kód commit `c2e3a45`.
Příkazy z kořene repa:

```bash
OVERVIEW_PY=/home/dev/projects/personal/qminers-templated/.venv/bin/python
OVERVIEW_INPUT=/home/dev/.t3/worktrees/qminers-templated/t3-b9b03309/logs/campaign/d02/train-v1
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 "$OVERVIEW_PY" -B \
  research/round1_overview_20261107/analyze.py \
  --artifacts "$OVERVIEW_INPUT" --out /tmp/round1-overview-new-results
"$OVERVIEW_PY" -B research/round1_overview_20261107/build_overview.py \
  --results /tmp/round1-overview-new-results/summary.json --out /tmp/round1-overview-new-html
"$OVERVIEW_PY" -B -m unittest research.round1_overview_20261107.test_overview -v
OVERVIEW_PLAYWRIGHT=/home/dev/.cache/uv/archive-v0/P15E4e-D_sAfuxa-/lib/python3.13/site-packages/playwright/driver/package \
  node research/round1_overview_20261107/verify_html.cjs
```

Vyber dosud neexistující výstupní cestu. Consumer odmítá jiný dataset, interval mimo přesný train nebo poškozený artefakt.
`verify_html.cjs` kontroluje uložený `overview.html` proti `results-v2/summary.json`, nikoli náhradní výstup v /tmp.
Playwright je závislost místního ověřovacího prostředí, nikoli submission. Kontrola nespouští server a zakazuje HTTP(S).

Pokud velké D02 artefakty již nejsou dostupné, zdroj je uchovaný v commitu
`947f1faf80447fb8216b8e6a9e08a472251845bd` na větvi `t3/train-causal-artifacts`.
V izolovaném vlastním checkoutu přesně tohoto commitu spusť producenta:

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 "$OVERVIEW_PY" -B \
  research/round1_execution_20261107/causal.py \
  --manifest experiments/datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json \
  --file /home/dev/projects/personal/qminers-templated/data/round1.csv.gz \
  --start-us 8661 --end-us 7200000000 --out /tmp/round1-d02-regenerated
```

Commit ověř pomocí `git cat-file -t 947f1faf80447fb8216b8e6a9e08a472251845bd`.
Producent používá i zdroj nezávislé reference z `research/data_recheck_20261107/recheck.py`, proto nestačí vytrhnout jediný soubor.
Tato obnova čte z raw souboru pouze povolený train. V běžící kampani ji koordinovat s vlastníkem D02 a limitem scanů;
není třeba ji dělat znovu, pokud ověřené společné artefakty existují.

Očekávané invarianty: 2 646 627 eventů, 225 286 matchů, reziduál 0, 71 999 grid bodů,
grid semantic SHA-256 `46ff1b42c3be35f259fe8cdc021c68f935d2b34bb3a31ae29aac2361e8172411`.
D02 gzip byte hash, runtime a absolutní cesty se při nové produkci mohou změnit; nepřejmenovávat nový receipt na starý.
Pro znovuvytvoření samotného HTML a grafů stačí commitnutý results-v2/summary.json, D02 artefakty nejsou potřeba.
