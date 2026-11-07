# r1-20261107-121500z-t22 — Filtrování kotací podle OFI

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](handoff.prepare.json) |
| Měření | [Hotovo](../runs/20261107T125627781749Z-74ceb63b207e/outcome.json) |
| Vyhodnocení | Čeká |
| Začlenění | Čeká |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

| Běh | Kandidát | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T125627781749Z-74ceb63b207e](../runs/20261107T125627781749Z-74ceb63b207e/outcome.json) | r1-20261107-121500z-t22-C001 | 362e8208 / train | Dokončeno | 227 | 892 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## 1. Hypotéza

OFI filtr přidá více než samotná nerovnováha.

Mechanismus: Round 1 campaign T22: Maker OFI filtr. Mechanism and dependencies: T18, S11. Prior sample conclusions are not transferred.

Kritérium před měřením: Srovnání T18 a T21 při shodném risku a účetním režimu. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: T17 no-trade; maker variants additionally T18 with identical engine/environment.

DAG: T22; tracking: runner; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

T22.prepare: standalone [strategy.py](strategy.py), one no-required-argument
`EventOFIMakerStrategy`. Parent T18 source commit
`43532f0bdfd8b2ffdf3c98eaee08f519d9a07256`, SHA-256
`dfb587c0b8068b6db20463c1c93cca06c12255bd21a8841dcfc69060dc6e0732`.
The copied D08 `ManagedOrder`/`OrderCore` prefix is byte-identical to T18
(SHA-256 `2a65166f0703b90020ad7c8f8e2b1c50159baf5b7f426c532357ff786878e735`).

Fixed prepared defaults: quantity 1, position cap 20, quote offset 0,
refresh 100000 us. The unpublished candidate draft records those defaults;
registration and economic replay belong to the coordinator.

For each public callback, aggregate only `owner='market'` orders at the best
bid and ask. With consecutive two-sided snapshots `(b0,a0,B0,A0)` and
`(b,a,B,A)`, event OFI is
`(b>=b0)*B - (b<=b0)*B0 - (a<=a0)*A + (a>=a0)*A0`.
This matches D02 `causal.ofi` and S11's explicit `d02_consecutive_two_sided`
policy, rather than S11's original empty-side sentinel initialization.
Missing either side invalidates the transition into and out of that state.
The first observation establishes a baseline without inferring prior flow.

Sum every valid event transition in `(now-100000,now]`, preserving row order
and intermediate decisions for equal timestamps. Skip both sides until a
full 100ms window has elapsed since initialization or the latest invalid
transition. Quiet valid windows have OFI 0. Buy is allowed for OFI >=0,
sell for OFI <=0; zero allows both. Invalid or disallowed quotes cancel
immediately once, including pending sends; no new sends occur while invalid.
New orders and price refresh retain T18's public-driven 100ms cadence, queue
retention for unchanged quotes, and replacement only after terminal confirmation.
Private callbacks only account through the unchanged core. Pending cancels
continue reserving capacity; at most one ID per side and two total.

OFI storage uses two fixed 100000-entry circular arrays. All events sharing
one integer microsecond are aggregated only after their individual transition
and decision have been processed. This is exact event summation, with no grid
sampling. Expiration work is amortized constant per stored timestamp, with
at most 100000 expirations in a callback. Public snapshot aggregation still
scales with the simulator-provided view, as in T18.

Verification uses D02 anchors, 1000 generated S11/D02 correspondences,
a 3000-event trailing-window oracle, dense ring wraparound, timestamp ties,
invalid transitions, causality, and controlled engine lifecycle/accounting
histories. [verification.txt](verification.txt) records **16/16 passed**.
Repository checks: **37/37 passed**; full output is in
[project-verification.txt](project-verification.txt), and exact commands and source
hashes are in [verification.json](verification.json).
The engine remains 5ms/FIFO/fee0/public20 and account mode
`flat-cold-start-market-history-eof-drain-v1`; engine and runner are unmodified.

## 3. Výsledky a rozhodnutí



Preparation limitations: synthetic checks establish mechanism and lifecycle only.
They do not measure Round 1 PnL, throughput, deployed sandbox acceptance, or
T22's required comparison with T18 and T21. Market-owned public liquidity can
still be affected by our executions and by the public 20-tick view; this is not
an independent shadow reconstruction of the untouched market tape. Future
same-timestamp rows are never used by the current callback.
Next test: coordinator freezes these committed bytes and explicitly authorizes
TRAIN comparison against T18/T21 under identical settings, including penalty,
terminal inventory, fill markout and runtime.

### Skutečný TRAIN výsledek

Kandidát r1-20261107-121500z-t22-C001, run 20261107T125627781749Z-74ceb63b207e.
{"abs_inventory_q50": 11, "abs_inventory_q68": 14, "abs_inventory_q95": 20, "abs_inventory_q997": 20, "breach_penalty": 0.0, "cash": -19877, "closed_position_cycles": 34, "drawdown_sampled": 892.0, "fills": 2120, "inventory": 2, "mark_price": 10052.0, "own_fill_events": 2120, "pnl": 227.0, "pnl_se": 984.9236485627674, "terminal_markout": 20104.0, "traded_volume": 2120}
Runtime 35.544024495000485s; source/účet/cap nezávisle ověřeny v coordinator-verification.json.
Delta proti T18 -2609.0. Žádný validation/test. Baseline se neopakovala.
