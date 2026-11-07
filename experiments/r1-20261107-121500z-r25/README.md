# r1-20261107-121500z-r25 — Latence

## 1. Hypotéza

Výsledek přežije 10/20 ms oproti základním 5 ms.

Mechanismus: Round 1 campaign R25: Latence. Mechanism and dependencies: T18, T21. Prior sample conclusions are not transferred.

Kritérium před měřením: Stejný kandidát a interval; změna enginu explicitně zachycena a ověřena; žádný --latency v dnešním runneru. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: T17 no-trade; maker variants additionally T18 with identical engine/environment.

DAG: R25; tracking: runner_extension_required; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

planned; not run. Implementace, přesné parametry a ověření budou připojeny před měřením. Engine 5 ms, FIFO, explicitní fees 0, public depth 20; flat-cold-start-market-history-eof-drain-v1. Pending cancel rezervuje kapacitu až do potvrzení.

## 3. Výsledky a rozhodnutí

not run / pending. Zdrojové request/outcome zůstanou v trackeru, analytické malé výstupy v tomto reportu. Žádné tvrzení o unseen výhodě.
