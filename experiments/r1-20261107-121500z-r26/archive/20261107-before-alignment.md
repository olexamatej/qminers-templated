# r1-20261107-121500z-r26 — Obnovování objednávek a pořadí ve frontě

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](../configs/r1-20261107-121500z-r26-C001.json) |
| Měření | [Hotovo](../runs/20261107T130012496288Z-d48249baba1e/outcome.json) |
| Vyhodnocení | Čeká |
| Začlenění | Čeká |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

| Běh | Kandidát | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T130012496288Z-d48249baba1e](../runs/20261107T130012496288Z-d48249baba1e/outcome.json) | r1-20261107-121500z-r26-C001 | 362e8208 / train | Dokončeno | 2818 | 514 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## 1. Hypotéza

Menší churn ušetří místo ve frontě a zlepší fill kvalitu.

Mechanismus: Round 1 campaign R26: Obnovování fronty. Mechanism and dependencies: T18. Prior sample conclusions are not transferred.

Kritérium před měřením: Předem dané 2 refresh politiky; PnL, fill markout, počet cancelů, čas na trhu. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: T17 no-trade; maker variants additionally T18 with identical engine/environment.

DAG: R26; tracking: runner; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření



## 3. Výsledky a rozhodnutí

Pomalá obnova nepřinesla zlepšení proti T18. Archivovat; zdroj, účet a pozice jsou ověřeny v [coordinator-verification.json](coordinator-verification.json).
