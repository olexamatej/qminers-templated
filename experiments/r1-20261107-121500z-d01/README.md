# r1-20261107-121500z-d01 — Původ a identita dat

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · high (odhad). Zpětně doplněno v [attribution.json](../attribution.json): Campaign experiment without a recorded delegate; coordinator model and effort assumed.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](../ROUND1_SPLITS.cs.md) |
| Měření | [Hotovo](../ROUND1_SPLITS.cs.md) |
| Vyhodnocení | [Hotovo](../ROUND1_SPLITS.cs.md) |
| Začlenění | [Začleněno](../ROUND1_SPLITS.cs.md) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## 1. Hypotéza

Ověřit zdroj, round, CSV hash, překryv a dosavadní přístupy.

Mechanismus: Round 1 campaign D01: Původ a identita. Mechanism and dependencies: . Prior sample conclusions are not transferred.

Kritérium před měřením: Jedna registrace kanonického CSV; skutečné hranice train/validation/test nebo check; nejasný původ výslovně uveden. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: independent reconstruction / naive zero predictor as appropriate.

DAG: D01; tracking: metadata; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření



## 3. Výsledky a rozhodnutí
