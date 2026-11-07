# r1-20261107-121500z-t17 — No trade

## 1. Hypotéza

Prázdná strategie dává nulový účet.

Mechanismus: Round 1 campaign T17: No trade. Mechanism and dependencies: D08. Prior sample conclusions are not transferred.

Kritérium před měřením: PnL=cash=inventory=penalty=own_fill_events=0 na příslušném splitu. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: T17 no-trade; maker variants additionally T18 with identical engine/environment.

DAG: T17; tracking: runner; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

T17.prepare dokončeno a nezávisle ověřeno koordinátorem: 2 syntetické testy skutečného enginu prošly. [Handoff](handoff.json), [testy](test_analysis.py). Strategie je byte-identická starter template (SHA-256 f6513d77cd9d83a6e5f8ab817ea196aa678b5ec6431f287872724da76ed9d2f3). V řízeném replayi cash/inventory/PnL/penalty/fills/volume přesně 0. Jde jen o technickou kontrolu; Round 1 měření čeká na D08. Engine 5 ms, FIFO, explicitní fees 0, public depth 20; flat-cold-start-market-history-eof-drain-v1. Pending cancel rezervuje kapacitu až do potvrzení.

## 3. Výsledky a rozhodnutí

not run / pending. Zdrojové request/outcome zůstanou v trackeru, analytické malé výstupy v tomto reportu. Žádné tvrzení o unseen výhodě.
