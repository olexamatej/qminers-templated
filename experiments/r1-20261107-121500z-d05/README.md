# r1-20261107-121500z-d05 — Rozpětí cen, hloubka knihy a pořadí objednávek

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6-luna · xhigh. Zpětně doplněno v [attribution.json](../attribution.json): Codex delegates recorded in research/round1_execution_20261107/delegations.*.json.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](handoff.json) |
| Měření | [Hotovo](results.measure.json) |
| Vyhodnocení | [Hotovo](results.measure.json) |
| Začlenění | [Začleněno](results.measure.json) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## 1. Hypotéza

Náklady crossing a množství před kotací omezují obchodovatelnost.

Mechanismus: Round 1 campaign D05: Spread depth fronta. Mechanism and dependencies: D02. Prior sample conclusions are not transferred.

Kritérium před měřením: Časově vážený spread/depth, public versus plná kniha, agregace podle ceny, oddělené vlastní orders. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: independent reconstruction / naive zero predictor as appropriate.

DAG: D05; tracking: external_analysis; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření



## 3. Výsledky a rozhodnutí

Přípravný stav byl `not run / pending`. Níže je připojen train-only výsledek D05.measure. Zdrojové request/outcome zůstanou v trackeru; analytický výstup je uložen v tomto experimentu. Žádné tvrzení o unseen výhodě.

### D05.measure — 2026-11-07

Použil jsem pouze hashově ověřené D02 artefakty `events.csv.gz` (2,646,627 řádků) a `grid_100ms.csv` (71,999 řádků), oba pro TRAIN `[8661,7200000000)` us. Koordinátorova kontrola D02 byla `pass`; zdrojový Round 1 tape jsem nečetl. Implementace na commitu `fe683d4d1d58ad73a7c0f08a3f39339267091341`, Python 3.13.15, měřicí průchod 14.82 s. Přesné příkazy, hash vstupů, prostředí a strojový výsledek: [results.measure.json](results.measure.json).

Přesné event-time skaláry, stav držen do dalšího event timestampu:

- Časově vážený spread byl **1.069920 ticku** během `7,199,039,395` us se dvěma stranami. Zamčená/překřížená kniha trvala 0 us.
- Empty bid trval `381,999` us, empty ask `569,945` us, obě strany empty `0` us. Událostní stavy pokryly celý interval; stav před prvním TRAIN eventem byl neznámý po dobu 0 us.
- FULL a PUBLIC20 průměrný bid depth byl shodně **2,875.794 lotů**; ask depth **2,835.454 lotů**. Public share byla pro obě strany 1.0. Přímé porovnání všech event řádků potvrdilo nulový rozdíl FULL minus PUBLIC20 na každé straně.
- Touch queue byla **1,316.197 lotů bid** a **1,294.777 ask**; nejlepší cenová úroveň leží v obou veřejných oknech.

První až pátá **kumulativní** PUBLIC occupied-level množství z pravidelného 100 ms as-of gridu (nikoli exact-event depth) měla průměry bid `1315.834, 2561.514, 2822.347, 2866.908, 2873.469` a ask `1296.174, 2530.665, 2785.504, 2830.492, 2836.520` lotů. Grid pokryl `7,199,900,000` us; před prvním grid sample zůstalo `91,339` us explicitně neznámých. Empty bid/ask v gridu trvaly `100,000` / `600,000` us. Hloubky jsou kumulativní přes prvních k obsazených veřejných cenových úrovní, ne marginální přírůstky.

D02 event scalar artefakt obsahuje agregované součty, nikoli ceny jednotlivých hladin. Proto nejsou vykresleny ani odhadnuty per-price profily. Vstup je market-only a nemá vlastní resting orders; výsledek neodvozuje vlastníka z order ID. Jde pouze o popisný TRAIN diagnostický výsledek, bez tracker běhu, PnL nebo obchodního tvrzení. Nejde o validační či test důkaz.

**Závěr:** agregovaná FULL depth se na tomto D02 TRAIN artefaktu shodovala s PUBLIC20 na všech eventech. To není důkaz obchodní výhody. Pokud se dodá neměnný full per-price D02 artefakt, jeden další test může porovnat per-price public-window masku s exact aggregate referencí; bez něj zde D05 končí bez vymyšleného cenového rozdělení.
