# Index stratégií a experimentov

Toto je centrálny rozcestník na `main`. Pred novým pokusom prejdi súvisiace metódy, ich výsledky a dôvody neúspechu. Pravidlá súťaže sú v [CORE_KNOWLEDGE.md](../CORE_KNOWLEDGE.md); pracovný postup v [AGENTS.md](../AGENTS.md) a v [skille market-experiment](../skills/market-experiment/SKILL.md).

**Aktuální Round 1 je zamknutý:** [hranice a pravidla](ROUND1_SPLITS.cs.md), [manifest `362e8208…`](datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Train do 7200 s, validation 7200–9600 s, test od 9600 s. Test je rezervovaný; zatím žádná celosouborová cenová analýza ani strategie přes celý Round 1. Starý `dd4e00…` je vývojová historická páska, nikoli Round 1.

**Praktické spouštění a zamknuté splity:** [návod k append-only runneru](WORKFLOW.cs.md). Reporty a tento katalog zůstávají lidským rozcestníkem; `experiment.py` ukládá strojové záznamy, které z reportu pouze odkazujeme. Neměnné revize hypotéz mají stejné ID jako report; kandidáti odkazují na konkrétní revizi, běhy na kandidáta. Důvod změny a výsledky motivující další revizi se uchovají. Katalog není druhý nezávislý seznam běhů.

Rychlá smyčka: `experiment.py doctor` → `new <id> --dataset <hash>` → vyplnit a registrovat drafty → `run` → `compare <run-id> --baseline <run-id>` → `note`. `compare --json` slouží agentům; běhy na jiných podmínkách odmítne. Registrace reportu na main a vlastní větev pro strategii zůstávají podle skillu.

## Stratégie v `strategies/`

Prítomnosť v tomto adresári sama osebe neznamená overený prínos. Nové povýšené stratégie musia odkazovať na experiment a konkrétny dôkaz.

| Stratégia / kód | Pôvod a mechanizmus | Dôkazy / obmedzenia | Zdrojový experiment |
| --- | --- | --- | --- |
| [TemplateStrategy](../strategies/template_strategy.py) | Starter: prázdne callbacky, neposiela objednávky; nulová baseline | Ověřeno na třech zamknutých blocích aktuální pásky: cash/pozice/PnL/penalty/fills 0; pouze kontrola infrastruktury | [Tracker smoke](r0-20261107-112900z-tracker-smoke/README.md) |
| [GLFTOFIStrategy](../strategies/glft_ofi.py) | Expozíciou kalibrované GLFT + L1 OFI | Prototype; len unregistered smoke, žiadne povýšenie | `r0-20261107-120000z-glft-event-ofi` |
| [TrendFollowerStrategy](../strategies/trend_follower.py) | Starter: čistý tok obchodov → jednolotový IOC v smere toku, striedanie strán | **Známa chyba:** po `CANCELED`/`REJECTED` neuvoľní príznak in-flight; [zdrojový rozpor s prezentáciou](../CORE_KNOWLEDGE.md). Bez uloženého merania v tomto archíve; nie overená stratégia | Starter, bez experimentu |

Táto počiatočná inventúra pokrýva stratégie trackované na `d489cd6`. Cudzie necommitnuté súbory neboli prevzaté. Pri pridaní ďalšieho `strategies/*.py` doplň riadok, aj keď jeho dôkazy sú zatiaľ neznáme.

## Experimenty

První registrovaný pokus níže ověřuje infrastrukturu; nehledá obchodní výhodu. Dřívější analýzy jsou [audit původního syntetického starteru](../research/sample_audit_20261107/REPORT.cs.md) a [recheck nahrazené pásky](../research/data_recheck_20261107/REPORT.cs.md). Jde o existující evidenci jiného vlákna, zde ji nepřebíráme ani zpětně nepředstíráme registraci před výsledky.

| ID / report | Metóda a parent / baseline | Vetva / kód | Stav / rozhodnutie | Výsledok a dôkazy | Povýšená stratégia |
| --- | --- | --- | --- | --- | --- |
| [r1-20261107-122133z-executable-hindsight](r1-20261107-122133z-executable-hindsight/README.md) | Engine-replayed one-second hindsight IOC policy; parent: static bound; baseline: no trading | `experiments/r1-20261107-122133z-executable-hindsight` | completed / archive | **285,229** feasible PnL; 195,374 lots; flat ending; zero penalty; [code](../hindsight_pnl.py); exact maximum unresolved | — |
| [r1-20261107-121554z-pnl-bound](r1-20261107-121554z-pnl-bound/README.md) | Offline flat-ending PnL upper bound; parent: none; baseline: no trading | `experiments/r1-20261107-121554z-pnl-bound` | completed / archive | Flat-ending upper bound **1,543,548,883**; [code](../pnl_upper_bound.py), [result](r1-20261107-121554z-pnl-bound/result.json); not an attainable simulator optimum | — |
| [r0-20261107-112900z-tracker-smoke](r0-20261107-112900z-tracker-smoke/README.md) | Nulová strategie; baseline: starter TemplateStrategy | `experiments/r0-20261107-112900z-tracker-smoke`; [kód](r0-20261107-112900z-tracker-smoke/strategy.py) | completed / archive | Train/validation/check: účet 0, 2 000 000 eventů; run důkazy v reportu; bez unseen tvrzení | — |


| [r0-20261107-121533z-linear-l1-alpha](r0-20261107-121533z-linear-l1-alpha/README.md) | 09: L1 ridge implementation; parent/baseline: report | `experiments/r0-20261107-121533z-linear-l1-alpha` | planned / pending | not run; fresh-data evaluation pending | — |
| [r0-20261107-121533z-mlofi-increment](r0-20261107-121533z-mlofi-increment/README.md) | 09: explicit multi-level feature implementation; parent/baseline: report | `experiments/r0-20261107-121533z-mlofi-increment` | planned / pending | not run; fresh-data evaluation pending | — |
| [r0-20261107-121533z-qas-inventory-price](r0-20261107-121533z-qas-inventory-price/README.md) | 10: QAS inventory price skew implementation; parent/baseline: report | `experiments/r0-20261107-121533z-qas-inventory-price` | planned / pending | not run; fresh-data evaluation pending | — |
| [r0-20261107-121533z-qas-alpha-price](r0-20261107-121533z-qas-alpha-price/README.md) | 10: QAS alpha price skew implementation; parent/baseline: report | `experiments/r0-20261107-121533z-qas-alpha-price` | planned / pending | not run; fresh-data evaluation pending | — |
| [r0-20261107-121533z-glft-correctness-audit](r0-20261107-121533z-glft-correctness-audit/README.md) | 11: GLFT correctness implementation; parent/baseline: report | `experiments/r0-20261107-121533z-glft-correctness-audit` | planned / pending | not run; fresh-data evaluation pending | — |
| [r0-20261107-121533z-glft-passive-comparison](r0-20261107-121533z-glft-passive-comparison/README.md) | 11: executable comparison tooling; parent/baseline: report | `experiments/r0-20261107-121533z-glft-passive-comparison` | planned / pending | not run; fresh-data evaluation pending | — |
| [r0-20261107-115622z-cost-gated-ioc](r0-20261107-115622z-cost-gated-ioc/README.md) | Plan08 cost-gated IOC; vlastní QI timing/cost test; baseline no-trade | `experiments/r0-20261107-115622z-cost-gated-ioc`; [kód](r0-20261107-115622z-cost-gated-ioc/strategy.py) | completed / archive | 12/12 testů; train strong-bucket alpha +0.183 vs cost 1.312 ticks, direct -1.129; gate abstain PnL 0; [evidence](r0-20261107-115622z-cost-gated-ioc/README.md) | — |
| [r0-20261107-120000z-glft-event-ofi](r0-20261107-120000z-glft-event-ofi/README.md) | Exposure-calibrated GLFT + event L1 OFI; parent AS; baseline matched OFI-off + no-trade | `experiments/r0-20261107-120000z-glft-event-ofi` | planned / pending | not run; disclosed unregistered prefix smoke only | — |
| [r0-20261107-120000z-offline-basket](r0-20261107-120000z-offline-basket/README.md) | Native canonical per-leg basket; parent synthetic prototype; baseline no-trade + residual-only hedge fit | `experiments/r0-20261107-120000z-offline-basket` | planned / pending | not run; not an official single-instrument strategy | — |
| [r0-20261107-120000z-deeplob-lite](r0-20261107-120000z-deeplob-lite/README.md) | Small spatial/temporal LOB model; parent DeepLOB/Inception; baseline no-trade + cleaned Deep MLOB | `experiments/r0-20261107-120000z-deeplob-lite` | planned / pending | not run | — |
| [r0-20261107-114338z-one-lot-passive](r0-20261107-114338z-one-lot-passive/README.md) | One-lot passive; parent/baseline: report | `experiments/r0-20261107-114338z-one-lot-passive`; [kód](r0-20261107-114338z-one-lot-passive/strategy.py) | completed / archive | 7 CLI runs + 5 tests; validation PnL 1182/1308 vs 0; sample evidence only; [report](r0-20261107-114338z-one-lot-passive/README.md) | — |
| [r0-20261107-114338z-passive-inventory-skew](r0-20261107-114338z-passive-inventory-skew/README.md) | Inventory participation skew; parent/baseline: report | `experiments/r0-20261107-114338z-passive-inventory-skew`; [kód](r0-20261107-114338z-passive-inventory-skew/strategy.py) | completed / archive | soft25; validation delta +95/0, strict criterion not met; all trials retained; [report](r0-20261107-114338z-passive-inventory-skew/README.md) | — |
| [r0-20261107-114338z-qi-withdrawal](r0-20261107-114338z-qi-withdrawal/README.md) | QI filter; parent/baseline: report | `experiments/r0-20261107-114338z-qi-withdrawal`; [kód](r0-20261107-114338z-qi-withdrawal/strategy.py) | completed / archive | 7 tests; train 1515 vs 2619, delta -1104; later validation not run after user steering; working prototype; [report](r0-20261107-114338z-qi-withdrawal/README.md) | — |
| [r0-20261107-114338z-l1-ofi](r0-20261107-114338z-l1-ofi/README.md) | Standard L1 OFI; parent/baseline: report | `experiments/r0-20261107-114338z-l1-ofi`; [kód](r0-20261107-114338z-l1-ofi/strategy.py) | completed / archive | 10 feature/interface tests; validation delta -569/-585; exact observer/CLI parity; [report](r0-20261107-114338z-l1-ofi/README.md) | — |
| [r0-20261107-114338z-market-trade-flow](r0-20261107-114338z-market-trade-flow/README.md) | Market-market signed flow; parent/baseline: report | `experiments/r0-20261107-114338z-market-trade-flow`; [kód](r0-20261107-114338z-market-trade-flow/strategy.py) | completed / archive | 10 feature/interface tests; validation delta -610/-493; exact observer/CLI parity; [report](r0-20261107-114338z-market-trade-flow/README.md) | — |
| [r0-20261107-114016z-order-lifecycle](r0-20261107-114016z-order-lifecycle/README.md) | Lifecycle kontrakt; parent: nový kód; baseline: engine + očekávané stavy | `experiments/r0-20261107-114016z-order-lifecycle`; [kód](r0-20261107-114016z-order-lifecycle/strategy.py) | completed / archive (technický kontrakt přijat) | [16/16 tests](r0-20261107-114016z-order-lifecycle/runs/contract-03/stderr.txt), nulová penalty; syntetický smoke +2 vs 0, bez ekonomického závěru | — |
| [r0-20261107-114016z-validation-harness](r0-20261107-114016z-validation-harness/README.md) | Isolated prefix validation; baseline: no-trade / manual sweep | experiments/r0-20261107-114016z-validation-harness; [runner](r0-20261107-114016z-validation-harness/harness.py) | completed / archive | [5 tests; no-trade 0; sweep −56; CLI parity](r0-20261107-114016z-validation-harness/evidence.json) | — |
| [r0-20261107-114421z-queue-persistence](r0-20261107-114421z-queue-persistence/README.md) | queue-persistence; parent: nový kód; baseline 03 dosud nezměřen | `experiments/r0-20261107-114421z-queue-persistence`; [kód](r0-20261107-114421z-queue-persistence/strategy.py) | blocked / pending (ekonomika čeká na 03) | [8/8 testů](r0-20261107-114421z-queue-persistence/runs/contracts-01/stderr.txt), syntetická ΔPnL 0, penalty 0; [report](r0-20261107-114421z-queue-persistence/README.md) | — |
| [r0-20261107-114421z-queue-conditioned-cancel](r0-20261107-114421z-queue-conditioned-cancel/README.md) | queue-conditioned-cancel; parent: nový kód; baseline 03 dosud nezměřen | `experiments/r0-20261107-114421z-queue-conditioned-cancel`; [kód](r0-20261107-114421z-queue-conditioned-cancel/strategy.py) | blocked / pending (ekonomika čeká na 03) | [11/11 testů](r0-20261107-114421z-queue-conditioned-cancel/runs/contracts-01/stderr.txt), syntetická ΔPnL 0, penalty 0; [report](r0-20261107-114421z-queue-conditioned-cancel/README.md) | — |

| [r0-20261107-115523z-inventory-participation](r0-20261107-115523z-inventory-participation/README.md) | Plan07 inventory-participation; parent lifecycle; baseline03 pending | `experiments/r0-20261107-115523z-inventory-participation`; [kód](r0-20261107-115523z-inventory-participation/strategy.py) | blocked / pending (technika ověřena, ekonomika čeká na 03) | [12/12 kontraktů](r0-20261107-115523z-inventory-participation/runs/contracts-05/stderr.txt); syntetický baseline/candidate +2/+2, Δ0, penalty0; ekonomika not run | — |
| [r0-20261107-115523z-inventory-price-skew](r0-20261107-115523z-inventory-price-skew/README.md) | Plan07 inventory-price-skew; parent lifecycle; baseline03 pending | `experiments/r0-20261107-115523z-inventory-price-skew`; [kód](r0-20261107-115523z-inventory-price-skew/strategy.py) | blocked / pending (technika ověřena, ekonomika čeká na 03) | [12/12 kontraktů](r0-20261107-115523z-inventory-price-skew/runs/contracts-05/stderr.txt); syntetický baseline/candidate +2/+2, Δ0, penalty0; ekonomika not run | — |
| [r0-20261107-115523z-size-robustness](r0-20261107-115523z-size-robustness/README.md) | Plan07 size-robustness; parent lifecycle; baseline03 pending | `experiments/r0-20261107-115523z-size-robustness`; [kód](r0-20261107-115523z-size-robustness/strategy.py) | blocked / pending (technika ověřena, ekonomika čeká na 03) | [12/12 kontraktů](r0-20261107-115523z-size-robustness/runs/contracts-05/stderr.txt); syntetický baseline/candidate +2/+2, Δ0, penalty0; ekonomika not run | — |
| [r0-20261107-115523z-risk-ioc-valve](r0-20261107-115523z-risk-ioc-valve/README.md) | Plan07 risk-ioc-valve; parent lifecycle; baseline03 pending | `experiments/r0-20261107-115523z-risk-ioc-valve`; [kód](r0-20261107-115523z-risk-ioc-valve/strategy.py) | blocked / pending (technika ověřena, ekonomika čeká na 03) | [12/12 kontraktů](r0-20261107-115523z-risk-ioc-valve/runs/contracts-05/stderr.txt); syntetický baseline/candidate +2/+2, Δ0, penalty0; ekonomika not run | — |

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

| [r1-20261107-121500z-d01](r1-20261107-121500z-d01/README.md) | D01: Původ a identita; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-d02](r1-20261107-121500z-d02/README.md) | D02: Kniha a objemová bilance; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-d03](r1-20261107-121500z-d03/README.md) | D03: Časování eventů; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-d04](r1-20261107-121500z-d04/README.md) | D04: Insert cancel IOC; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-d05](r1-20261107-121500z-d05/README.md) | D05: Spread depth fronta; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-d06](r1-20261107-121500z-d06/README.md) | D06: Volatilita a režimy; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-d07](r1-20261107-121500z-d07/README.md) | D07: Odezva na událost; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-d08](r1-20261107-121500z-d08/README.md) | D08: Správce příkazů; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-s09](r1-20261107-121500z-s09/README.md) | S09: Imbalance touch; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-s10](r1-20261107-121500z-s10/README.md) | S10: Imbalance více cen; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-s11](r1-20261107-121500z-s11/README.md) | S11: Event OFI; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-s12](r1-20261107-121500z-s12/README.md) | S12: Agresivní objem; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-s13](r1-20261107-121500z-s13/README.md) | S13: Momentum; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-s14](r1-20261107-121500z-s14/README.md) | S14: Návrat ceny; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-s15](r1-20261107-121500z-s15/README.md) | S15: Ústup likvidity; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-s16](r1-20261107-121500z-s16/README.md) | S16: Podmínění režimem; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-t17](r1-20261107-121500z-t17/README.md) | T17: No trade; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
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
| [r1-20261107-121500z-r29](r1-20261107-121500z-r29/README.md) | R29: Nákladová rezerva; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-r30](r1-20261107-121500z-r30/README.md) | R30: Stabilita v čase; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-r31](r1-20261107-121500z-r31/README.md) | R31: Náhodný filtr; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-r32](r1-20261107-121500z-r32/README.md) | R32: Odebrání složek; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |

## Finalization 09–12 (new attempts)

| ID | Parent | State | Evidence |
| --- | --- | --- | --- |
| [r0-20261107-123500z-linear-l1-alpha](r0-20261107-123500z-linear-l1-alpha/README.md) | handoff registration / 01–08 | completed / archive; functional prototype | Technical PASS; economic new-data NOT RUN; see report |
| [r0-20261107-123500z-mlofi-increment](r0-20261107-123500z-mlofi-increment/README.md) | handoff registration / 01–08 | completed / archive; functional prototype | Technical PASS; economic new-data NOT RUN; see report |
| [r0-20261107-123500z-qas-inventory-price](r0-20261107-123500z-qas-inventory-price/README.md) | handoff registration / 01–08 | completed / archive; functional prototype | Technical PASS; economic new-data NOT RUN; see report |
| [r0-20261107-123500z-qas-alpha-price](r0-20261107-123500z-qas-alpha-price/README.md) | handoff registration / 01–08 | completed / archive; functional prototype | Technical PASS; economic new-data NOT RUN; see report |
| [r0-20261107-123500z-glft-correctness-audit](r0-20261107-123500z-glft-correctness-audit/README.md) | handoff registration / 01–08 | completed / archive; functional prototype | Technical PASS; economic new-data NOT RUN; see report |
| [r0-20261107-123500z-glft-passive-comparison](r0-20261107-123500z-glft-passive-comparison/README.md) | handoff registration / 01–08 | completed / archive; functional prototype | Technical PASS; economic new-data NOT RUN; see report |
| [r0-20261107-123500z-integration-artifacts](r0-20261107-123500z-integration-artifacts/README.md) | handoff registration / 01–08 | completed / archive; functional prototype | Technical PASS; economic new-data NOT RUN; see report |
