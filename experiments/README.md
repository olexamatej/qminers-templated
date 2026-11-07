# Index stratégií a experimentov

Toto je centrálny rozcestník na `main`. Pred novým pokusom prejdi súvisiace metódy, ich výsledky a dôvody neúspechu. Pravidlá súťaže sú v [CORE_KNOWLEDGE.md](../CORE_KNOWLEDGE.md); pracovný postup v [AGENTS.md](../AGENTS.md) a v [skille market-experiment](../skills/market-experiment/SKILL.md).

**Aktuální Round 1 je zamknutý:** [hranice a pravidla](ROUND1_SPLITS.cs.md), [manifest `362e8208…`](datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Train do 7200 s, validation 7200–9600 s, test od 9600 s. Test zůstává rezervovaný pro omezené hodnocení; pozdější whole-tape přístup jiného workflow je doložen níže. Starý `dd4e00…` je vývojová historická páska, nikoli Round 1.

**Praktické spouštění a zamknuté splity:** [návod k append-only runneru](WORKFLOW.cs.md). Reporty a tento katalog zůstávají lidským rozcestníkem; `experiment.py` ukládá strojové záznamy, které z reportu pouze odkazujeme. Neměnné revize hypotéz mají stejné ID jako report; kandidáti odkazují na konkrétní revizi, běhy na kandidáta. Důvod změny a výsledky motivující další revizi se uchovají. Katalog není druhý nezávislý seznam běhů.

Rychlá smyčka: `experiment.py doctor` → `new <id> --dataset <hash>` → vyplnit a registrovat drafty → `run` → `compare <run-id> --baseline <run-id>` → `note`. `compare --json` slouží agentům; běhy na jiných podmínkách odmítne. Registrace reportu na main a vlastní větev pro strategii zůstávají podle skillu.

**Vyhodnocení existující evidence (7. 11.):** [ranking a omezení](../research/experiment_evaluation_20261107/REPORT.md). C001 maker vede podle Round 1 train PnL, C002 cap20 je konzervativní alternativa, ridge je nejsilnější změřený predikční pokus bez doloženého trading přínosu. Na archivované větvi jsou výslovné whole-tape hindsight reporty pro stejný Round 1 hash: rezervu proto nelze označit za týmově neprohlédnutou. Hranice a běžná pravidla přístupu zůstávají zamknuté; [zdroje rozporu](../CORE_KNOWLEDGE.md#current-data--round-1-november-7-2026).

## Stratégie v `strategies/`

Prítomnosť v tomto adresári sama osebe neznamená overený prínos. Nové povýšené stratégie musia odkazovať na experiment a konkrétny dôkaz.

| Stratégia / kód | Pôvod a mechanizmus | Dôkazy / obmedzenia | Zdrojový experiment |
| --- | --- | --- | --- |
| [TemplateStrategy](../strategies/template_strategy.py) | Starter: prázdne callbacky, neposiela objednávky; nulová baseline | Ověřeno na třech zamknutých blocích aktuální pásky: cash/pozice/PnL/penalty/fills 0; pouze kontrola infrastruktury | [Tracker smoke](r0-20261107-112900z-tracker-smoke/README.md) |
| [TrendFollowerStrategy](../strategies/trend_follower.py) | Starter: čistý tok obchodov → jednolotový IOC v smere toku, striedanie strán | **Známa chyba:** po `CANCELED`/`REJECTED` neuvoľní príznak in-flight; [zdrojový rozpor s prezentáciou](../CORE_KNOWLEDGE.md). Bez uloženého merania v tomto archíve; nie overená stratégia | Starter, bez experimentu |
| [InventoryMarketMaker](../strategies/inventory_market_maker.py) | Tým (LufyCZ, `d8f7e02`): pasivní touch maker, +1 tick při spreadu ≥3, pozice ±100 včetně pending | Round 1 **train**: +245 851 vs no-trade, penalty 0, 6/6 bloků; validation/test neotevřeny; vývojová evidence | [r1-20261107-123100z-inventory-mm-audit](r1-20261107-123100z-inventory-mm-audit/README.md) |

Táto počiatočná inventúra pokrýva stratégie trackované na `d489cd6`. Cudzie necommitnuté súbory neboli prevzaté. Pri pridaní ďalšieho `strategies/*.py` doplň riadok, aj keď jeho dôkazy sú zatiaľ neznáme.

## Experimenty

První registrovaný pokus níže ověřuje infrastrukturu; nehledá obchodní výhodu. Dřívější analýzy jsou [audit původního syntetického starteru](../research/sample_audit_20261107/REPORT.cs.md) a [recheck nahrazené pásky](../research/data_recheck_20261107/REPORT.cs.md). Jde o existující evidenci jiného vlákna, zde ji nepřebíráme ani zpětně nepředstíráme registraci před výsledky.

| ID / report | Metóda a parent / baseline | Vetva / kód | Stav / rozhodnutie | Výsledok a dôkazy | Povýšená stratégia |
| --- | --- | --- | --- | --- | --- |
| [r0-20261107-112900z-tracker-smoke](r0-20261107-112900z-tracker-smoke/README.md) | Nulová strategie; baseline: starter TemplateStrategy | `experiments/r0-20261107-112900z-tracker-smoke`; [kód](r0-20261107-112900z-tracker-smoke/strategy.py) | completed / archive | Train/validation/check: účet 0, 2 000 000 eventů; run důkazy v reportu; bez unseen tvrzení | — |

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

## Round 1 campaign 2026-11-07

| [r1-20261107-121500z-d01](r1-20261107-121500z-d01/README.md) | D01: Původ a identita; baseline dle reportu | vlastní delegovaná větev | prepared / pending | příprava PASS; economic not run | — |
| [r1-20261107-121500z-d02](r1-20261107-121500z-d02/README.md) | D02: Kniha a objemová bilance; baseline dle reportu | vlastní delegovaná větev | prepared / pending | příprava PASS; economic not run | — |
| [r1-20261107-121500z-d03](r1-20261107-121500z-d03/README.md) | D03: Časování eventů; baseline dle reportu | vlastní delegovaná větev | prepared / pending | příprava PASS; economic not run | — |
| [r1-20261107-121500z-d04](r1-20261107-121500z-d04/README.md) | D04: Insert cancel IOC; baseline dle reportu | vlastní delegovaná větev | prepared / pending | příprava PASS; economic not run | — |
| [r1-20261107-121500z-d05](r1-20261107-121500z-d05/README.md) | D05: Spread depth fronta; baseline dle reportu | vlastní delegovaná větev | prepared / pending | příprava PASS; economic not run | — |
| [r1-20261107-121500z-d06](r1-20261107-121500z-d06/README.md) | D06: Volatilita a režimy; baseline dle reportu | vlastní delegovaná větev | prepared / pending | příprava PASS; economic not run | — |
| [r1-20261107-121500z-d07](r1-20261107-121500z-d07/README.md) | D07: Odezva na událost; baseline dle reportu | vlastní delegovaná větev | prepared / pending | příprava PASS; economic not run | — |
| [r1-20261107-121500z-d08](r1-20261107-121500z-d08/README.md) | D08: Správce příkazů; baseline dle reportu | vlastní delegovaná větev | prepared / pending | příprava PASS; economic not run | — |
| [r1-20261107-121500z-s09](r1-20261107-121500z-s09/README.md) | S09: Imbalance touch; baseline dle reportu | [příprava](r1-20261107-121500z-s09/handoff.json) | prepared / pending | 14 synthetic tests PASS; economic not run | — |
| [r1-20261107-121500z-s10](r1-20261107-121500z-s10/README.md) | S10: Imbalance více cen; baseline dle reportu | vlastní delegovaná větev | prepared / pending | příprava PASS; economic not run | — |
| [r1-20261107-121500z-s11](r1-20261107-121500z-s11/README.md) | S11: Event OFI; baseline dle reportu | [příprava](r1-20261107-121500z-s11/handoff.json) | prepared / pending | 10 synthetic tests PASS; economic not run | — |
| [r1-20261107-121500z-s12](r1-20261107-121500z-s12/README.md) | S12: Agresivní objem; baseline dle reportu | vlastní delegovaná větev | prepared / pending | příprava PASS; economic not run | — |
| [r1-20261107-121500z-s13](r1-20261107-121500z-s13/README.md) | S13: Momentum; baseline dle reportu | vlastní delegovaná větev | prepared / pending | příprava PASS; economic not run | — |
| [r1-20261107-121500z-s14](r1-20261107-121500z-s14/README.md) | S14: Návrat ceny; baseline dle reportu | vlastní delegovaná větev | prepared / pending | příprava PASS; economic not run | — |
| [r1-20261107-121500z-s15](r1-20261107-121500z-s15/README.md) | S15: Ústup likvidity; baseline dle reportu | vlastní delegovaná větev | prepared / pending | příprava PASS; economic not run | — |
| [r1-20261107-121500z-s16](r1-20261107-121500z-s16/README.md) | S16: Podmínění režimem; baseline dle reportu | vlastní delegovaná větev | prepared / pending | příprava PASS; economic not run | — |
| [r1-20261107-121500z-t17](r1-20261107-121500z-t17/README.md) | T17: No trade; baseline dle reportu | `t3/prepare-no-trade-check`; [kód](r1-20261107-121500z-t17/strategy.py) | completed / archive | train PnL0, penalty0, fills0; [run](runs/20261107T122828140921Z-bffc725b80ee/outcome.json) | — |
| [r1-20261107-121500z-t18](r1-20261107-121500z-t18/README.md) | T18: Základní maker; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-t19](r1-20261107-121500z-t19/README.md) | T19: Širší kotace; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-t20](r1-20261107-121500z-t20/README.md) | T20: Inventory skew; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-t21](r1-20261107-121500z-t21/README.md) | T21: Maker imbalance filtr; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-t22](r1-20261107-121500z-t22/README.md) | T22: Maker OFI filtr; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-t23](r1-20261107-121500z-t23/README.md) | T23: Taker momentum; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-t24](r1-20261107-121500z-t24/README.md) | T24: Taker návrat; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-r25](r1-20261107-121500z-r25/README.md) | R25: Latence; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-r26](r1-20261107-121500z-r26/README.md) | R26: Obnovování fronty; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-r27](r1-20261107-121500z-r27/README.md) | R27: Velikost; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-r28](r1-20261107-121500z-r28/README.md) | R28: Limit rizika; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-r29](r1-20261107-121500z-r29/README.md) | R29: Nákladová rezerva; baseline dle reportu | [příprava](r1-20261107-121500z-r29/handoff.json) | prepared / pending | 5 synthetic tests PASS; economic not run | — |
| [r1-20261107-121500z-r30](r1-20261107-121500z-r30/README.md) | R30: Stabilita v čase; baseline dle reportu | vlastní delegovaná větev | prepared / pending | příprava PASS; economic not run | — |
| [r1-20261107-121500z-r31](r1-20261107-121500z-r31/README.md) | R31: Náhodný filtr; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-r32](r1-20261107-121500z-r32/README.md) | R32: Odebrání složek; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |

| [r1-20261107-122600z-overview-splits](r1-20261107-122600z-overview-splits/README.md) | Train overview a audit 120/40/40; parent D02, historický recheck | `experiments/r1-20261107-122600z-overview-splits` | planned / pending | not run; external analysis, rezervy zavřené | — |

## Samostatné experimenty Round 1

| ID / report | Metóda a parent / baseline | Vetva / kód | Stav / rozhodnutie | Výsledok a dôkazy | Povýšená stratégia |
| --- | --- | --- | --- | --- | --- |
| [r1-20261107-123100z-inventory-mm-audit](r1-20261107-123100z-inventory-mm-audit/README.md) | Audit týmového InventoryMarketMaker (C001) + cap20 (C002) + skew0.02 (C003); parent: strategies/inventory_market_maker.py ff12c8d5; baseline: no-trade C000 | `experiments/r1-20261107-123100z-inventory-mm-audit`; [kód](r1-20261107-123100z-inventory-mm-audit/strategy.py) | completed / promote (Round 1 train) | Train PnL C001 **+245 851** vs 0, penalty 0, 6/6 bloků kladných; C002 +87 906; C003 +130 019; [compare](r1-20261107-123100z-inventory-mm-audit/compare-train.md), [report](r1-20261107-123100z-inventory-mm-audit/README.md) | [InventoryMarketMaker](../strategies/inventory_market_maker.py) |
| [r1-20261107-125300z-ridge-mid-signal](r1-20261107-125300z-ridge-mid-signal/README.md) | Kauzální ridge predikce mid (h 0.2/1/5 s) z qi1, qi3, OFI, flow, momentum; fit 0–80 min train, hodnocení 80–120 min; baseline nulový prediktor + OLS qi1 | `experiments/r1-20261107-125300z-ridge-mid-signal`; [kód](r1-20261107-125300z-ridge-mid-signal/features.py) | completed / archive | 1 s: OOS R² **0.096**, corr 0.311 vs qi1 0.243; 0.2 s R² 0.178; 5 s R² 0.016; [fit-report](r1-20261107-125300z-ridge-mid-signal/fit-report.json) | — |
| [r1-20261107-125300z-alpha-mm-combos](r1-20261107-125300z-alpha-mm-combos/README.md) | C001 maker + predikce: skew, pull, ladder, taker exit a kombinace; baseline C001 `…e23134dc6c55` | `experiments/r1-20261107-125300z-alpha-mm-combos`; [kód](r1-20261107-125300z-alpha-mm-combos/strategy.py) | completed / pending | b5+b6 (80–120 min train): C001 85 608; **A2 pull 88 854 (+3.8 %)**; skew/ladder/exit/kombinace horší; kontrola: náhodná strana 77 905, opačná 67 629; [report](r1-20261107-125300z-alpha-mm-combos/README.md) | — |
