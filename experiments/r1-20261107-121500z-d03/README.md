# r1-20261107-121500z-d03 — Časování eventů

## 1. Hypotéza

Intenzita a mezery určují skutečné zpoždění příkazů.

Mechanismus: Round 1 campaign D03: Časování eventů. Mechanism and dependencies: D02. Prior sample conclusions are not transferred.

Kritérium před měřením: Kvantily interarrival, bursty, mezery a skutečná aktivace vůči požadované latenci. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: independent reconstruction / naive zero predictor as appropriate.

DAG: D03; tracking: external_analysis; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

planned; not run. Implementace, přesné parametry a ověření budou připojeny před měřením. Engine 5 ms, FIFO, explicitní fees 0, public depth 20; flat-cold-start-market-history-eof-drain-v1. Pending cancel rezervuje kapacitu až do potvrzení.

## 3. Výsledky a rozhodnutí

not run / pending. Zdrojové request/outcome zůstanou v trackeru, analytické malé výstupy v tomto reportu. Žádné tvrzení o unseen výhodě.

### TRAIN measurement checkpoint

[Skutečné výsledky](results.measure.json), [handoff](handoff.measure.json).
2 646 627 eventů; median interarrival 1794 us; 350 420 sub-5ms burstů,
97.50 % eventů; 416 469 mezer >=5ms. Hypotetické odeslání v každém eventu:
median čekání od ready do dalšího public callbacku 1908 us, p99 14580 us,
2 pravostranně cenzorované hodnoty. Nejde o měření skutečné aktivace;
bez private action párování zůstává tento díl hypotézy inconclusive.
Koordinátor přečetl source a znovu spustil 17 syntetických testů: PASS.
Další test: skutečné submission/private activation/public callback podle ID.
