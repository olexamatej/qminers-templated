# r0-20261107-112900z-tracker-smoke — průchod evidencí bez obchodování

| Pole | Hodnota |
| --- | --- |
| Typ / kolo / autor | Infrastrukturní smoke; round neznámý, prefix r0 neprokazuje původ dat / Codex |
| Větev | `experiments/r0-20261107-112900z-tracker-smoke` |
| Stav / rozhodnutí | planned / pending |
| Registrace | 2026-11-07 UTC, před měřením runnerem |
| Parent / baseline | [starter TemplateStrategy](../../strategies/template_strategy.py), beze změn z `7fceba2`; baseline je nulový účet bez obchodů |
| Hypotéza | [neměnná revize 1](../hypotheses/r0-20261107-112900z-tracker-smoke/r1.json) |
| Kód | [strategy.py](strategy.py), přesná kopie starteru; nic se nepromuje |

## 1. Hypotéza

Prázdná strategie musí na každém ze tří zamknutých bloků skončit bez obchodů a s nulovou cash, inventory, penalty a PnL. Kritérium: všechny běhy `completed`, uvedené hodnoty i počet vlastních fillů přesně 0; zachovaný parent řetězec a totožné zachycené zdroje/data. Cíl není predikce ani zisková strategie, netunujeme žádný parametr.

Dataset má 2 miliony eventů a **celý byl již analyzován**. Původ a round neznámé. [Registrace a splity](../datasets/dd4e00e281abe50c9a19e16c147ccbc0b5b69835fee567f00136402ef1e01d08.json): train `[27441,2874961923)`, validation `[2874961923,4312429164)`, check `[4312429164,5749896406)` v mikrosekundách. Hranice přebíráme z existujícího auditu. Check není unseen.

## 2. Mechanismus

Zatím neověřený celý průchod na této pásce: registrace → kandidát → snapshot → train → `--from` validation → `--from` check → nová interpretační poznámka. Strategie neposílá příkazy. Engine si ze starší historie rekonstruuje market knihu/FIFO bez callbacků strategie; každý měřený blok má nový účet i stav strategie. Žádné ML, labely ani purge nejsou použitelné pro tento smoke. Params `{}`, seed 0; risk nastavení původního CLI 5 ms, hloubka 20, pozice 100, potential 1000, penalty 10000/s.

Omezení: nulová strategie neověří obchodní výhodu ani sama neprověří nenulové účetnictví. To samostatně ověřují projektové testy včetně fill ledgeru, IOC, cancel race a penalizace. Přehled runneru a metodiky: [WORKFLOW.cs.md](../WORKFLOW.cs.md).

## 3. Výsledky po spuštění

**not run**. Budou doplněna skutečná run ID, metriky a rozhodnutí. Důkazy budou odkazovat na společné `experiments/runs/`, bez druhé kopie.

## Průběžné pokusy

| UTC | Pokus | Skutečný výsledek |
| --- | --- | --- |
| 11:27 | Plný `uv sync --offline --cache-dir /tmp/qminers-analysis-uv-cache` | Selhal: pandas 3.0.6 není v cache, síť je zakázaná; žádná změna pyproject/lockfile |
| 11:28 | Minimální lokální Python 3.13.15 + pydantic 2.14.1 z cache | Prostředí připravené, bez vědeckých balíků; nepředstírá plný soutěžní environment |
| 11:31 | `.venv/bin/python -m unittest discover -s tests -v` | 29 testů prošlo; timeout/process death, immutable records, final race, účty a časové hranice. Upload testy jsou mockované, žádný upload |
