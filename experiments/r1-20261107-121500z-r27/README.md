# r1-20261107-121500z-r27 — Velikost

## 1. Hypotéza

Zisk roste s velikostí bez neúměrných výstupních nákladů.

Mechanismus: Round 1 campaign R27: Velikost. Mechanism and dependencies: T18. Prior sample conclusions are not transferred.

Kritérium před měřením: Velikost a cap odděleně deklarované; PnL/lot, inventory, terminal markout. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: T17 no-trade; maker variants additionally T18 with identical engine/environment.

DAG: R27; tracking: runner; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

planned; not run. Implementace, přesné parametry a ověření budou připojeny před měřením. Engine 5 ms, FIFO, explicitní fees 0, public depth 20; flat-cold-start-market-history-eof-drain-v1. Pending cancel rezervuje kapacitu až do potvrzení.

## 3. Výsledky a rozhodnutí

not run / pending. Zdrojové request/outcome zůstanou v trackeru, analytické malé výstupy v tomto reportu. Žádné tvrzení o unseen výhodě.

### Skutečný TRAIN výsledek

Kandidát r1-20261107-121500z-r27-C001, run 20261107T125806381402Z-d078c1701bb1.
{"abs_inventory_q50": 10, "abs_inventory_q68": 14, "abs_inventory_q95": 19, "abs_inventory_q997": 20, "breach_penalty": 0.0, "cash": -116523, "closed_position_cycles": 829, "drawdown_sampled": 331.0, "fills": 17119, "inventory": 12, "mark_price": 10052.0, "own_fill_events": 17318, "pnl": 4101.0, "pnl_se": 997.9304324935148, "terminal_markout": 120624.0, "traded_volume": 34190}
Runtime 30.642623022955377s; source/účet/cap nezávisle ověřeny v coordinator-verification.json.
Delta proti T18 1265.0. Žádný validation/test. Baseline se neopakovala.
