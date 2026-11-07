# r1-20261107-121500z-d03 — Časování událostí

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

Intenzita a mezery určují skutečné zpoždění příkazů.

Mechanismus: Round 1 campaign D03: Časování eventů. Mechanism and dependencies: D02. Prior sample conclusions are not transferred.

Kritérium před měřením: Kvantily interarrival, bursty, mezery a skutečná aktivace vůči požadované latenci. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: independent reconstruction / naive zero predictor as appropriate.

DAG: D03; tracking: external_analysis; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření



## 3. Výsledky a rozhodnutí



### TRAIN measurement checkpoint

[Skutečné výsledky](results.measure.json), [handoff](handoff.measure.json).
2 646 627 eventů; median interarrival 1794 us; 350 420 sub-5ms burstů,
97.50 % eventů; 416 469 mezer >=5ms. Hypotetické odeslání v každém eventu:
median čekání od ready do dalšího public callbacku 1908 us, p99 14580 us,
2 pravostranně cenzorované hodnoty. Nejde o měření skutečné aktivace;
bez private action párování zůstává tento díl hypotézy inconclusive.
Koordinátor přečetl source a znovu spustil 17 syntetických testů: PASS.
Další test: skutečné submission/private activation/public callback podle ID.
