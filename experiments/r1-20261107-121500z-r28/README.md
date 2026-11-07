# r1-20261107-121500z-r28 — Limit rizika

## 1. Hypotéza

Výsledek nezávisí jen na velké směrové expozici.

Mechanismus: Round 1 campaign R28: Limit rizika. Mechanism and dependencies: T18, T20. Prior sample conclusions are not transferred.

Kritérium před měřením: Předem dané 2 cap hodnoty uvnitř penalty-free pásma, delta PnL/propad/pozice. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: T17 no-trade; maker variants additionally T18 with identical engine/environment.

DAG: R28; tracking: runner; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

planned; not run. Implementace, přesné parametry a ověření budou připojeny před měřením. Engine 5 ms, FIFO, explicitní fees 0, public depth 20; flat-cold-start-market-history-eof-drain-v1. Pending cancel rezervuje kapacitu až do potvrzení.

## 3. Výsledky a rozhodnutí

not run / pending. Zdrojové request/outcome zůstanou v trackeru, analytické malé výstupy v tomto reportu. Žádné tvrzení o unseen výhodě.

### Skutečný TRAIN výsledek

Kandidát r1-20261107-121500z-r28-C001, run 20261107T125851072737Z-bf4d5d98c215.
{"abs_inventory_q50": 5, "abs_inventory_q68": 7, "abs_inventory_q95": 10, "abs_inventory_q997": 10, "breach_penalty": 0.0, "cash": -68323, "closed_position_cycles": 791, "drawdown_sampled": 174.0, "fills": 17175, "inventory": 7, "mark_price": 10052.0, "own_fill_events": 17175, "pnl": 2041.0, "pnl_se": 513.9621059978822, "terminal_markout": 70364.0, "traded_volume": 17175}
Runtime 31.230529616004787s; source/účet/cap nezávisle ověřeny v coordinator-verification.json.
Delta proti T18 -795.0. Žádný validation/test. Baseline se neopakovala.
