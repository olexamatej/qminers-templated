# Index stratégií a experimentov

Toto je centrálny rozcestník na `main`. Pred novým pokusom prejdi súvisiace metódy, ich výsledky a dôvody neúspechu. Pravidlá súťaže sú v [CORE_KNOWLEDGE.md](../CORE_KNOWLEDGE.md); pracovný postup v [AGENTS.md](../AGENTS.md) a v [skille market-experiment](../skills/market-experiment/SKILL.md).

**Praktické spouštění a zamknuté splity:** [návod k append-only runneru](WORKFLOW.cs.md). Reporty a tento katalog zůstávají lidským rozcestníkem; `experiment.py` ukládá strojové záznamy, které z reportu pouze odkazujeme. Neměnné revize hypotéz mají stejné ID jako report; kandidáti odkazují na konkrétní revizi, běhy na kandidáta. Důvod změny a výsledky motivující další revizi se uchovají. Katalog není druhý nezávislý seznam běhů.

Rychlá smyčka: `experiment.py doctor` → `new <id> --dataset <hash>` → vyplnit a registrovat drafty → `run` → `compare <run-id> --baseline <run-id>` → `note`. `compare --json` slouží agentům; běhy na jiných podmínkách odmítne. Registrace reportu na main a vlastní větev pro strategii zůstávají podle skillu.

## Stratégie v `strategies/`

Prítomnosť v tomto adresári sama osebe neznamená overený prínos. Nové povýšené stratégie musia odkazovať na experiment a konkrétny dôkaz.

| Stratégia / kód | Pôvod a mechanizmus | Dôkazy / obmedzenia | Zdrojový experiment |
| --- | --- | --- | --- |
| [TemplateStrategy](../strategies/template_strategy.py) | Starter: prázdne callbacky, neposiela objednávky; nulová baseline | Ověřeno na třech zamknutých blocích aktuální pásky: cash/pozice/PnL/penalty/fills 0; pouze kontrola infrastruktury | [Tracker smoke](r0-20261107-112900z-tracker-smoke/README.md) |
| [TrendFollowerStrategy](../strategies/trend_follower.py) | Starter: čistý tok obchodov → jednolotový IOC v smere toku, striedanie strán | **Známa chyba:** po `CANCELED`/`REJECTED` neuvoľní príznak in-flight; [zdrojový rozpor s prezentáciou](../CORE_KNOWLEDGE.md). Bez uloženého merania v tomto archíve; nie overená stratégia | Starter, bez experimentu |
| [MarketMakerStrategy](../strategies/market_maker.py) | Pasívny maker: jedna LIMIT kotácia na stranu/úroveň pri touch, inventory skew, worst-case limit 95 | Round 1 validation 80 605 (predošlé defaulty 52 776), penalty 0; validation čiastočne exponovaná, test neotvorený | [mm-capacity](r1-20261107-123500z-mm-capacity/README.md) |
| [ASMarketMakerStrategy](../strategies/as_market_maker.py) | Avellaneda–Stoikov + EWMA volatilita + markout gate (port z my-quant) | Round 1 train 6 756 pri defaultoch; bez reportu, neoverená | bez experimentu |
| [SignalTakerStrategy](../strategies/signal_taker.py) | Cost-gated IOC taker (mean reversion / momentum / microprice) | Round 1 train 600 (61 fills); bez reportu, neoverená | bez experimentu |

Táto počiatočná inventúra pokrýva stratégie trackované na `d489cd6`. Cudzie necommitnuté súbory neboli prevzaté. Pri pridaní ďalšieho `strategies/*.py` doplň riadok, aj keď jeho dôkazy sú zatiaľ neznáme.

## Experimenty

První registrovaný pokus níže ověřuje infrastrukturu; nehledá obchodní výhodu. Dřívější analýzy jsou [audit původního syntetického starteru](../research/sample_audit_20261107/REPORT.cs.md) a [recheck nahrazené pásky](../research/data_recheck_20261107/REPORT.cs.md). Jde o existující evidenci jiného vlákna, zde ji nepřebíráme ani zpětně nepředstíráme registraci před výsledky.

| ID / report | Metóda a parent / baseline | Vetva / kód | Stav / rozhodnutie | Výsledok a dôkazy | Povýšená stratégia |
| --- | --- | --- | --- | --- | --- |
| [r0-20261107-112900z-tracker-smoke](r0-20261107-112900z-tracker-smoke/README.md) | Nulová strategie; baseline: starter TemplateStrategy | `experiments/r0-20261107-112900z-tracker-smoke`; [kód](r0-20261107-112900z-tracker-smoke/strategy.py) | completed / archive | Train/validation/check: účet 0, 2 000 000 eventů; run důkazy v reportu; bez unseen tvrzení | — |
| [r1-20261107-123500z-mm-capacity](r1-20261107-123500z-mm-capacity/README.md) | Väčšie využitie inventory budgetu (95 lotov, 2 úrovne, soft 80, skew 0.01); parent: market_maker `d0de030`; baseline: C001 (pôvodné defaulty) | `feat/market-making-strategies`; [kód](r1-20261107-123500z-mm-capacity/strategy.py) | completed / promote | Validation 80 605 vs 52 776 (+53 %), train 147 964 vs 101 339, penalty 0; [runs v reporte](r1-20261107-123500z-mm-capacity/README.md#3-results) | [market_maker.py](../strategies/market_maker.py) |

Pre nový riadok použi tento formát a nahraď všetky zástupné hodnoty:

```markdown
| [<id>](<id>/README.md) | <metóda>; parent: <report alebo starter>; baseline: <zdroj + revízia> | [experiments/<id>](https://github.com/olexamatej/qminers-templated/tree/experiments/<id>); [kód na vetve](https://github.com/olexamatej/qminers-templated/blob/experiments/<id>/experiments/<id>/strategy.py) | planned / pending | not run | — |
```

Po merge nahraď odkaz na kód relatívnym `<id>/strategy.py` a pripoj dôkazy z `<id>/runs/<run-id>/result.json`. Pri bežiacom pokuse je report už na `main`, zdrojový kód je zatiaľ na uvedenej vetve. Odkaz na kód začne fungovať po jej pushnutí; lokálne ho nájdeš cez `git show experiments/<id>:experiments/<id>/strategy.py`. Registrácia sama vetvu nepublikuje.

Stav práce a rozhodnutie sú oddelené:

| Pole | Hodnoty |
| --- | --- |
| Stav | `planned` → `running` → `completed`; `blocked` pri konkrétnej prekážke |
| Rozhodnutie | `pending`, `promote` (splnené kritérium), `archive` (neúspech alebo nepriekazný výsledok) |

Aj chyba pri spustení alebo neúspešný nápad dostane report, dôkazy a rozhodnutie. `promote` musí uviesť dataset/okno a baseline; nejde o všeobecné tvrdenie o ziskovosti.

## Kde čo žije

Nové měřené běhy vytvářej přes `experiment.py` podle [návodu](WORKFLOW.cs.md). Sdílená umístění `datasets/`, `hypotheses/`, `configs/` a `runs/<run-id>/` jsou neměnná; report `experiments/<id>/README.md` na ně odkazuje. `request.json` nahrazuje ručně psané `command.txt`/`provenance.md`, uchovává i kód enginu a runneru v `source/`. `outcome.json` uchovává metriky nebo chybu, runtime a exit status; původní malé `result.json`/`metadata.json` se kopírují automaticky. Nové interpretace patří do `note`, nové vysvětlení do nové revize hypotézy. Oprava původních strojových záznamů přepsáním není dovolena.

Následující původní struktura zůstává podporovaná pro ruční/legacy běhy; nevytvářej k automatickému běhu ještě její duplicitní kopii:

```text
main
├── experiments/README.md                      tento index vrátane rozpracovaných pokusov
├── experiments/<id>/README.md                 hypotéza, mechanizmus, výsledky, rozhodnutie
├── experiments/<id>/strategy.py               posledná experimentálna verzia po merge
├── experiments/<id>/runs/<run-id>/            malé, nemenné dôkazy jednotlivých behov
│   ├── strategy.py                            presne tá verzia, ktorá sa spustila
│   ├── command.txt, provenance.md             príkaz, hashe, revízia, konfigurácia, prostredie
│   ├── result.json, metadata.json             pôvodný výstup úspešného simulátora
│   └── stdout.txt, stderr.txt, exit-code.txt   priebeh a prípadné zlyhanie
└── strategies/<name>.py                       overený prínos + existujúce startery

experiments/<id>                               vlastná Git vetva každého pokusu
logs/<id>/<run-id>/                            veľké lokálne výstupy, ignorované Gitom
data/                                         lokálne vstupy, ignorované Gitom
```

Všetky ukončené vetvy sa mergujú cez `--no-ff`: neúspešný kód zostane izolovaný v `experiments/`, úspešná metóda sa môže navyše preniesť do `strategies/`. Tak možno z `main` čítať aj spustiť starý pokus bez prepínania vetiev. Vetvy a pôvodné commity zachovaj. Ak nový pokus stojí na starom, založ ho z aktuálneho `main`, skopíruj potrebný zdroj a uveď parent; nepokračuj úpravami uzavretého reportu.

## Čo stačí na reprodukciu

Pre každý beh ulož konkrétny príkaz, snapshot stratégie a jeho SHA-256, vstupný SHA-256 a pôvod dát/kolo, rozsah času, code commit, všetky parametre a nastavenia simulátora, Python/dependency verzie alebo hash lockfile, čas spustenia, runtime a exit status. `metadata.json` samo neobsahuje hash zdroja, dát ani všetky nastavenia; doplň ich do `provenance.md`. Zmeraj candidate aj baseline a prepoj ich run ID. Neopisuj len najlepší bod sweepu: zachovaj konfigurácie a výsledky všetkých vyhodnotených variantov alebo kompaktnú tabuľku s odkazmi na ich behy.

Výstupy z `logs/` sa automaticky necommitujú. Do `runs/` skopíruj malé originálne `result.json` a `metadata.json`; pri páde nechaj chybu bez predstieraného výsledku. PnL krivku, modelové metriky alebo diagnostiku prilož, keď podopierajú záver; hromadné logy a dáta sem nekopíruj. Výsledok bez dostupného vstupu označ obmedzenou reprodukovateľnosťou a uveď, odkiaľ vstup získať.

## Opätovné testovanie z `main`

Po merge možno spustiť uloženú verziu aj neskôr, napríklad:

```bash
uv run exchange-simulator --strategy experiments/<id>/runs/<run-id>/strategy.py --backtest /absolute/path/to/round.csv --log-dir logs/<id>/retest-01 --public-depth 20 --no-logs
```

Zástupné hodnoty nahraď skutočnými cestami. Nový výsledok zaznamenaj ako nový run alebo nadväzujúci experiment s aktuálnou verziou simulátora; staré dôkazy neprepisuj. Povýšená stratégia musí zostať samostatným submission súborom, nesmie pri behu importovať archív experimentov.
