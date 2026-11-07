# r1-20261107-135748z-c004-standalone — standalone C004 a sizing kontrola

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](preflight.json) |
| Měření | [Čeká](preflight.json) |
| Vyhodnocení | [Čeká](preflight.json) |
| Začlenění | [Čeká](preflight.json) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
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

Měření zatím neprovedeno. Výsledky budou v existujícím trackeru; parent baseline se neopakuje, pokud kontext souhlasí. Finální soubor použít pouze po reprodukční kontrole. Bez submission/push/main merge.
