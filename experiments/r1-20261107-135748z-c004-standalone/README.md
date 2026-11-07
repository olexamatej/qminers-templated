# r1-20261107-135748z-c004-standalone — standalone C004 a sizing kontrola

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](summary.json) |
| Měření | [Hotovo](summary.json) |
| Vyhodnocení | [Hotovo](summary.json) |
| Začlenění | [Začleněno](summary.json) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T135924395456Z-6f296d7bfd08](../runs/20261107T135924395456Z-6f296d7bfd08/outcome.json) | r1-20261107-135748z-c004-standalone-C001 | — | 362e8208 / train | Selhalo | — | — | — | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | — | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T135924446604Z-b59bc78f3cd2](../runs/20261107T135924446604Z-b59bc78f3cd2/outcome.json) | r1-20261107-135748z-c004-standalone-C002 | — | 362e8208 / train | Selhalo | — | — | — | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | — | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T140211006308Z-c500ada30b9a](../runs/20261107T140211006308Z-c500ada30b9a/outcome.json) | r1-20261107-135748z-c004-standalone-C001 | — | 362e8208 / train | Dokončeno | 87906 | 107 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 732.551 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T140312728279Z-6df9a2989470](../runs/20261107T140312728279Z-6df9a2989470/outcome.json) | r1-20261107-135748z-c004-standalone-C002 | — | 362e8208 / train | Dokončeno | 71439 | 120 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 595.326 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Autor původní strategie: LufyCZ, commit `d8f7e02`. Lokální navazující experiment koordinátora; explicitní požadavek uživatele ponechat práci ve worktree má přednost před obvyklou registrací/sloučením na main. Žádný zápis do main, sdíleného prostředí ani cizích reportů.

## 1. Hypotéza

Standalone s výchozími lot20/cap20 reprodukuje změřenou nativní baseline bez předávání params. Jedna varianta lot10/cap20 ověří citlivost na velikost objednávky. [Parent baseline](../runs/20261107T132925000872Z-c686eaefeacb/outcome.json), [původ a předchozí výběr](../../research/round1_execution_20261107/FINAL.cs.md).

Předem stanovená kritéria: C001 přesně shodné PnL, účet, filly, objem a sampled DD s baseline; actual filled+pending bounds včetně cancelů v[-20,20]. C002: report bez ohledu na úspěch, nula penalty, bounds<=20 a kladný příspěvek ve všech třech předem daných40min TRAIN blocích. Žádný sweep ani přepínání vítěze podle tohoto doplňku.

Pouze dataset `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`, TRAIN[8661,7200000000)µs,2646627 eventů. Stejný nativní engine,Python3.13.15,5ms,FIFO,fees0,public20 a účet flat-cold-start-market-history-eof-drain-v1. Validation/eval ani test zde nespouštět. Historický full-tape přístup je doložen jiným auditem; tyto výsledky nejsou unseen důkaz.

## 2. Mechanismus a ověření

[strategy.py](strategy.py) zachovává přesně policy parenta; jediná změna jsou dva constructor defaulty200→20 a100→20. C001 params={}, C002 params={"lot_size":10}. Ostatní defaulty:max_orders3,skew0,edge0.5,improve1,max_position20. AST kontrola prokázala shodu všech ostatních uzlů. No-argument konstrukce, importy a skutečný TRAIN replay ověří standalone rozhraní; žádné opakování širokých syntetických sad.

Parametry v průběhu měření nezměnit. Pending cancely drží rezervaci až do potvrzení. Skutečné lifecycle logy poslouží k auditu účtu a směrových worst-case bounds. Tři bloky jsou příspěvky jednoho souvislého účtu, nikoli resetované replaye.

## 3. Výsledky a rozhodnutí

| Kandidát | TRAIN run | PnL | Δ baseline | sampled DD | Penalty | Filled IDs | Lots | I | Runtime s |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| C001 | [20261107T140211006308Z-c500ada30b9a](../runs/20261107T140211006308Z-c500ada30b9a/outcome.json) | 87906 | 0 | 107 | 0 | 23200 | 400634 | 20 | 26.700 |
| C002 | [20261107T140312728279Z-6df9a2989470](../runs/20261107T140312728279Z-6df9a2989470/outcome.json) | 71439 | -16467 | 120 | 0 | 37746 | 350970 | 20 | 17.314 |

C001 běžel s params `{}`. Všechny account metriky a PnL se přesně rovnají existující nativní baseline A014. Hashově jsou byte-identické také fills.csv,events.csv,book_deltas.csv,pnl.csv,trades.csv. [Přísný tracker compare](compare-standalone-baseline.json) prošel; žádná baseline se navíc nepočítala.

| Varianta | Continuous TRAIN blok1 | Blok2 | Blok3 | Pending-risk bounds | Kontrol odeslání |
|---|---:|---:|---:|---|---:|
| C001 | 28756 | 29634 | 29516 | [-20,20] | 40114 |
| C002 | 23393 | 23834 | 24212 | [-20,20] | 62039 |

Lot10 zachoval 81.27% PnL lot20. PnL kleslo o16 467 (18.73%), objem o12.40%; sampled DD vzrostl107→120. Poloviční velikost jednotlivého orderu neznamená poloviční objem nebo riziko při stejném cap20 a více uskutečněných objednávkách. Všechny tři bloky zůstaly kladné. [Přísné párové srovnání](compare-lot10-lot20.json).

**Rozhodnutí:** ponechat lot20/cap20. Standalone dodávka reprodukuje baseline. Lot10 je kladná lokální sizing kontrola, má ale nižší PnL a vyšší sampled DD. Žádné další ladění ani nové validation rozhodování; původní zmrazený výběr zůstává zachován. Jedna perturbace na známém TRAIN není statistický důkaz obecné robustnosti.

## 4. Dodaný soubor a ověření

- [Standalone lot20/cap20](../../strategies/archive/round1/inventory_market_maker_cap20.py) — jedna třída, volání konstruktoru bez argumentů, přesná byte-kopie skutečně změřeného snapshotu C001.
- SHA-256 `ab0441c64f70784de35f579dd338d77ec738a36a605dd844f674e3b8996d8f26`.
- [Strojové shrnutí](summary.json), [pending risk C001](risk-C001.json), [pending risk C002](risk-C002.json), [continuous bloky C001](blocks-C001.json), [continuous bloky C002](blocks-C002.json).
- Ověření: AST shoda policy kromě dvou defaultů; import a no-arg konstrukce; dva skutečné nativní TRAIN replaye; strict compare s přesným kontextem; account/fill/cancel/remaining reconciliation a audit každého sendu. Široké starší testy nebyly opakovány.
- Native moduly byly ověřeny proti neměnnému A014 snapshotu a zkopírovány pouze do ignorované části tohoto worktree. Sdílená `.venv` se používala pro čtení, bez uv sync, instalace nebo rebuild na main.
- První dva starty byly přerušeny koordinátorem po zjištění souběžných replayů: exit130, bez úspěšného outcome/PnL tvrzení. Pokusy jsou v trackeru zachovány. Následné úspěšné běhy proběhly sériově s nice19 a jedním compute threadem.
- Při dokončení měření změny a registry zůstaly na lokální větvi `research/round1-dag-execution-20261107`. Uživatel následně výslovně autorizoval sloučení přes --no-ff a push do main. Běhy druhého vlákna ani jeho prostředí nebyly měněny. Žádný nový eval/validation/test ani submission.
