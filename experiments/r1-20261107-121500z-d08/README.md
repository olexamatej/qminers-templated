# r1-20261107-121500z-d08 — Správce příkazů

## 1. Hypotéza

Callbacky, pending cancel, partial fill a EOF neporušují účetní stav.

Mechanismus: Round 1 campaign D08: Správce příkazů. Mechanism and dependencies: D01. Prior sample conclusions are not transferred.

Kritérium před měřením: Řízené scénáře: cash/inventory přesně z fills, pending kapacita, warm-up, EOF; všechny povinné příklady projdou. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: independent reconstruction / naive zero predictor as appropriate.

DAG: D08; tracking: project_checks; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

planned; not run. Implementace, přesné parametry a ověření budou připojeny před měřením. Engine 5 ms, FIFO, explicitní fees 0, public depth 20; flat-cold-start-market-history-eof-drain-v1. Pending cancel rezervuje kapacitu až do potvrzení.

## 3. Výsledky a rozhodnutí

not run / pending. Zdrojové request/outcome zůstanou v trackeru, analytické malé výstupy v tomto reportu. Žádné tvrzení o unseen výhodě.
