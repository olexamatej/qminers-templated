# r0-20261107-112900z-tracker-smoke — průchod evidencí bez obchodování

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · high (odhad). Zpětně doplněno v [attribution.json](../attribution.json): Report names Codex as author; model and effort assumed from the later campaign.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T113303592051Z-7254ee725782](../runs/20261107T113303592051Z-7254ee725782/outcome.json) | r0-tracker-smoke-C001 | — | dd4e00e2 / train | Dokončeno | 0 | 0 | 0 |
| [20261107T113331338003Z-b3c6a6ecd6aa](../runs/20261107T113331338003Z-b3c6a6ecd6aa/outcome.json) | r0-tracker-smoke-C001 | — | dd4e00e2 / validation | Dokončeno | 0 | 0 | 0 |
| [20261107T113400378375Z-42d66bd98399](../runs/20261107T113400378375Z-42d66bd98399/outcome.json) | r0-tracker-smoke-C001 | — | dd4e00e2 / check | Dokončeno | 0 | 0 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| Typ / kolo / autor | Infrastrukturní smoke; round neznámý, prefix r0 neprokazuje původ dat / Codex |
| Větev | `experiments/r0-20261107-112900z-tracker-smoke` |

| Registrace | 2026-11-07 UTC, před měřením runnerem |
| Parent / baseline | [starter TemplateStrategy](../../strategies/template_strategy.py), beze změn z `7fceba2`; baseline je nulový účet bez obchodů |
| Hypotéza | [neměnná revize 1](../hypotheses/r0-20261107-112900z-tracker-smoke/r1.json) |
| Kandidát | [r0-tracker-smoke-C001](../configs/r0-tracker-smoke-C001.json), zaregistrován před měřením |
| Kód | [strategy.py](strategy.py), přesná kopie starteru; nic se nepromuje |

## 1. Hypotéza

Prázdná strategie musí na každém ze tří zamknutých bloků skončit bez obchodů a s nulovou cash, inventory, penalty a PnL. Kritérium: všechny běhy `completed`, uvedené hodnoty i počet vlastních fillů přesně 0; zachovaný parent řetězec a totožné zachycené zdroje/data. Cíl není predikce ani zisková strategie, netunujeme žádný parametr.

Dataset má 2 miliony eventů a **celý byl již analyzován**. Původ a round neznámé. [Registrace a splity](../datasets/dd4e00e281abe50c9a19e16c147ccbc0b5b69835fee567f00136402ef1e01d08.json): train `[27441,2874961923)`, validation `[2874961923,4312429164)`, check `[4312429164,5749896406)` v mikrosekundách. Hranice přebíráme z existujícího auditu. Check není unseen.

## 2. Mechanismus

Ověřený celý průchod na této pásce: registrace → kandidát → snapshot → train → `--from` validation → `--from` check → nová interpretační poznámka. Strategie neposílá příkazy. Engine si ze starší historie rekonstruuje market knihu/FIFO bez callbacků strategie; každý měřený blok má nový účet i stav strategie. Žádné ML, labely ani purge nejsou použitelné pro tento smoke. Params `{}`, seed 0; risk nastavení původního CLI 5 ms, hloubka 20, pozice 100, potential 1000, penalty 10000/s.

Omezení: nulová strategie neověří obchodní výhodu ani sama neprověří nenulové účetnictví. To samostatně ověřují projektové testy včetně fill ledgeru, IOC, cancel race a penalizace. Přehled runneru a metodiky: [WORKFLOW.cs.md](../WORKFLOW.cs.md).

## 3. Výsledky po spuštění

Skutečně spuštěno 2026-11-07 11:33–11:34 UTC v lokálním Pythonu 3.13.15 + pydantic 2.14.1. Všechny výsledky `completed`, exit code 0; cash, inventory, PnL, breach penalty, traded volume a vlastní fills přesně 0. Hypotéza i zdroje byly commitnuté před měřením (`6f16c12`, `ecc9aaf`).

| Split / run, odkaz na outcome | Měřených eventů | Runtime celého pokusu | Skutečný konec, us |
| --- | ---: | ---: | ---: |
| [train: 20261107T113303592051Z-7254ee725782](../runs/20261107T113303592051Z-7254ee725782/outcome.json) | 999 958 | 6,309 s | 2874959275 |
| [validation: 20261107T113331338003Z-b3c6a6ecd6aa](../runs/20261107T113331338003Z-b3c6a6ecd6aa/outcome.json) | 500 043 | 6,296 s | 4312424478 |
| [check: 20261107T113400378375Z-42d66bd98399](../runs/20261107T113400378375Z-42d66bd98399/outcome.json) | 499 999 | 7,828 s | 5749896405 |

Přesné příkazy pro tyto běhy:

```bash
.venv/bin/python experiment.py run --config experiments/configs/r0-tracker-smoke-C001.json --split train
.venv/bin/python experiment.py run --from 20261107T113303592051Z-7254ee725782 --split validation
.venv/bin/python experiment.py run --from 20261107T113331338003Z-b3c6a6ecd6aa --split check
.venv/bin/python experiment.py history r0-20261107-112900z-tracker-smoke
```

Vedle každého outcome jsou původní `result.json`, `metadata.json`, úplný `request.json` s hashi/worker command/prostředím a `source/` se skutečným kódem. [Interpretace](../runs/20261107T113400378375Z-42d66bd98399/notes/) je nový soubor. Data mají canonical SHA-256 `dd4e00e281abe50c9a19e16c147ccbc0b5b69835fee567f00136402ef1e01d08`, strategie `f6513d77cd9d83a6e5f8ab817ea196aa678b5ec6431f287872724da76ed9d2f3`; všechny běhy používají totožný frozen bundle. Měřené eventy celkem 2 000 000, bez překryvu. Úplné lokální logy jsou v `logs/experiments/<run-id>/`, ignorované Gitem; kopii dat lze obnovit příkazem `cache` z návodu.

Rozhodnutí **archive**: předem zadané infrastrukturní kritérium splněno. Žádný signál ani strategie se nepromuje. Zůstává použitelné jako nulová baseline na těchto blocích a v tomto účetním režimu. Nevypovídá o nezávislé výhodě, jiném prostředí ani private skóre.

## Průběžné pokusy

| UTC | Pokus | Skutečný výsledek |
| --- | --- | --- |
| 11:27 | Plný `uv sync --offline --cache-dir /tmp/qminers-analysis-uv-cache` | Selhal: pandas 3.0.6 není v cache, síť je zakázaná; žádná změna pyproject/lockfile |
| 11:28 | Minimální lokální Python 3.13.15 + pydantic 2.14.1 z cache | Prostředí připravené, bez vědeckých balíků; nepředstírá plný soutěžní environment |
| 11:31 | `.venv/bin/python -m unittest discover -s tests -v` | 29 testů prošlo; timeout/process death, immutable records, final race, účty a časové hranice. Upload testy jsou mockované, žádný upload |
| 11:33–11:34 | Tři skutečné běhy z tabulky | Všechny completed, účet 0, přesný parent řetězec; 2 miliony měřených eventů |
| 11:34 | Stávající `research/sample_audit_20261107/test_analysis.py` a `research/data_recheck_20261107/test_recheck.py` přes pytest v původním analytickém prostředí | 13 kontrol prošlo, bez opakování analýzy datasetu a bez změny cizích výstupů |
