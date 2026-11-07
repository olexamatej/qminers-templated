# r1-20261107-121500z-t19 — Širší kotace

## 1. Hypotéza

Ústup o tick zlepší cenu fillů dost na vyvážení nižší četnosti.

Mechanismus: Round 1 campaign T19: Širší kotace. Mechanism and dependencies: T18. Prior sample conclusions are not transferred.

Kritérium před měřením: Delta PnL proti T18 při stejném risku plus fills a markouty. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: T17 no-trade; maker variants additionally T18 with identical engine/environment.

DAG: T19; tracking: runner; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

planned; not run. Implementace, přesné parametry a ověření budou připojeny před měřením. Engine 5 ms, FIFO, explicitní fees 0, public depth 20; flat-cold-start-market-history-eof-drain-v1. Pending cancel rezervuje kapacitu až do potvrzení.

## 3. Výsledky a rozhodnutí

not run / pending. Zdrojové request/outcome zůstanou v trackeru, analytické malé výstupy v tomto reportu. Žádné tvrzení o unseen výhodě.

### Skutečný TRAIN výsledek

Kandidát r1-20261107-121500z-t19-C001, run 20261107T125725154616Z-aa3dbd14595a.
{"abs_inventory_q50": 8, "abs_inventory_q68": 11, "abs_inventory_q95": 19, "abs_inventory_q997": 20, "breach_penalty": 0.0, "cash": 52908, "closed_position_cycles": 76, "drawdown_sampled": 765.0, "fills": 2721, "inventory": -5, "mark_price": 10053.0, "own_fill_events": 2721, "pnl": 2643.0, "pnl_se": 844.2616150411211, "terminal_markout": -50265.0, "traded_volume": 2721}
Runtime 30.57600184698822s; source/účet/cap nezávisle ověřeny v coordinator-verification.json.
Delta proti T18 -193.0. Žádný validation/test. Baseline se neopakovala.
