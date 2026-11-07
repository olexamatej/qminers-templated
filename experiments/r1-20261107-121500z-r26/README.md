# r1-20261107-121500z-r26 — Obnovování fronty

## 1. Hypotéza

Menší churn ušetří místo ve frontě a zlepší fill kvalitu.

Mechanismus: Round 1 campaign R26: Obnovování fronty. Mechanism and dependencies: T18. Prior sample conclusions are not transferred.

Kritérium před měřením: Předem dané 2 refresh politiky; PnL, fill markout, počet cancelů, čas na trhu. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: T17 no-trade; maker variants additionally T18 with identical engine/environment.

DAG: R26; tracking: runner; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

planned; not run. Implementace, přesné parametry a ověření budou připojeny před měřením. Engine 5 ms, FIFO, explicitní fees 0, public depth 20; flat-cold-start-market-history-eof-drain-v1. Pending cancel rezervuje kapacitu až do potvrzení.

## 3. Výsledky a rozhodnutí

not run / pending. Zdrojové request/outcome zůstanou v trackeru, analytické malé výstupy v tomto reportu. Žádné tvrzení o unseen výhodě.

### Skutečný TRAIN výsledek

Kandidát r1-20261107-121500z-r26-C001, run 20261107T130012496288Z-d48249baba1e.
{"abs_inventory_q50": 9, "abs_inventory_q68": 13, "abs_inventory_q95": 19, "abs_inventory_q997": 20, "breach_penalty": 0.0, "cash": -117806, "closed_position_cycles": 347, "drawdown_sampled": 514.0, "fills": 11138, "inventory": 12, "mark_price": 10052.0, "own_fill_events": 11138, "pnl": 2818.0, "pnl_se": 908.7946072864003, "terminal_markout": 120624.0, "traded_volume": 11138}
Runtime 30.971243580046576s; source/účet/cap nezávisle ověřeny v coordinator-verification.json.
Delta proti T18 -18.0. Žádný validation/test. Baseline se neopakovala.
