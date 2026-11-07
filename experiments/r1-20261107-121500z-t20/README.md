# r1-20261107-121500z-t20 — Posun kotací podle otevřené pozice

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · high. Zpětně doplněno v [attribution.json](../attribution.json): Codex delegates recorded in research/round1_execution_20261107/delegations.*.json.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](handoff.prepare.json) |
| Měření | [Hotovo](../runs/20261107T125519628183Z-ea8aed8cea8e/outcome.json) |
| Vyhodnocení | Čeká |
| Začlenění | Čeká |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T125519628183Z-ea8aed8cea8e](../runs/20261107T125519628183Z-ea8aed8cea8e/outcome.json) | r1-20261107-121500z-t20-C001 | — | 362e8208 / train | Dokončeno | 1590 | 68 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## 1. Hypotéza

Silnější cenové řízení pozice sníží ztráty či propady.

Mechanismus: Round 1 campaign T20: Inventory skew. Mechanism and dependencies: T18. Prior sample conclusions are not transferred.

Kritérium před měřením: Delta proti T18 při stejném cap; posoudit PnL i drawdown, nevybírat jen lepší metriku. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: T17 no-trade; maker variants additionally T18 with identical engine/environment.

DAG: T20; tracking: runner; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

T20.prepare copies the exact T18 standalone source SHA-256
`dfb587c0b8068b6db20463c1c93cca06c12255bd21a8841dcfc69060dc6e0732`
from implementation commit `43532f0bdfd8b2ffdf3c98eaee08f519d9a07256`.
Only the strategy class/name and quote-price policy change. The D08 core
prefix remains byte-for-byte identical, SHA-256
`2a65166f0703b90020ad7c8f8e2b1c50159baf5b7f426c532357ff786878e735`,
original core commit `a2e80cb036ebbfe071a8400187680461ce1785f2`.
The single no-required-argument subclass is `InventorySkewMakerStrategy`.

The no-argument defaults and unpublished candidate draft are fixed at
`quantity=1`, `position_limit=20`, `quote_offset=0`, `refresh_us=100000`.
T18 constructor parameters remain available for controlled checks; no parameter
search or threshold tuning has been performed. The skew divisor is a literal 5,
with no tunable coefficient:

- Bid target = best market bid minus `quote_offset` minus `max(0, inventory)//5`.
- Ask target = best market ask plus `quote_offset` plus `max(0, -inventory)//5`.

The asymmetry applies to the side that increases the existing exposure. A long
position moves only the bid outward; the ask that reduces inventory stays at
market touch. A short position moves only the ask outward; the reducing bid
stays at touch. Absolute inventory 0–4 adds zero ticks, 5–9 one, 10–14 two,
15–19 three, and 20 four (the core blocks further same-side orders at cap).
Neither side moves toward the opposite touch. This suppresses accumulation
without making the reducing side more aggressive than T18. The target is
computed from filled inventory, while capacity independently reserves all
pending sends, resting residuals, and pending cancels. Own orders are excluded
from the aggregated market touch. Empty sides and nonpositive bid targets
cancel once and suppress new sends.

All remaining T18 policy is retained: at most one order per side, two total;
unchanged prices retain FIFO priority; public-driven 100ms decision cadence;
changed prices cancel first and wait for terminal confirmation and another
eligible public callback. Private callbacks only update accounting. A fill
reducing inventory updates the target on the next eligible public callback,
which can require cancel-confirm-replace rather than immediate repricing.
EOF drains pending actions without private resubmission. State is bounded.

### Technical verification

Selected methods: L0 engine examples, L1 exhaustive finite inventory/price
relationships, and L2 controlled lifecycle histories. The 16 T18 checks are
copied into this scope and load the final standalone file through the project
loader. Four T20 checks add all 41 reachable integer inventories, no-argument
one-lot accumulation to +5 and -5, reducing fills in both directions that unwind
skew with cancel reservations held until confirmation, and a nonpositive bid
caused by skew. The inherited histories cover partial fills, fill/cancel races,
EOF activation, market-only aggregation, cap, prefix reconstruction and unchanged
quote stability. Seeds 11/23/47/101 each generate 300 synthetic rows; every
history must contain fills and cancels. Each callback checks worst-case
inventory plus same-side reservations. Independent engine trade CSV totals
must match core cash, inventory, volume and fill count. Final reservations must
match the actual resting engine book.

All fixtures are temporary synthetic CSVs. The original tape, cache and D02
economic artifacts are unnecessary and were not read. Engine/runner remain
unchanged versus `6f1d726`; 5ms/FIFO/fee 0/public 20, penalty-free band 100,
hard potential cap 1000 and penalty 10000/s. Account convention:
`flat-cold-start-market-history-eof-drain-v1`. Python is 3.13.15 and all checks
set `OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=1`.

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 /home/dev/projects/personal/qminers-templated/.venv/bin/python -m unittest discover -s experiments/r1-20261107-121500z-t20 -p test_strategy.py -v
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 /home/dev/projects/personal/qminers-templated/.venv/bin/python -m unittest discover -s tests -v
git diff --check
git diff 6f1d726 -- simulator experiment_tools
```

Artifacts: [strategy.py](strategy.py) is the standalone coordinator input;
[candidate.json](candidate.json) is an unpublished C001 draft with explicit
parameters and no auxiliary artifacts. [test_strategy.py](test_strategy.py)
is a normal unittest harness within this experiment. Actual technical outputs
are [verification.txt](verification.txt),
[project-verification.txt](project-verification.txt) and
[verification.json](verification.json). [handoff.prepare.json](handoff.prepare.json)
records the actual implementation commit and hashes. These are preparation
receipts, not tracker runs or economic result artifacts.

## 3. Výsledky a rozhodnutí

Prepared / pending. 20/20 focused technical checks PASS and 37/37 repository
checks PASS (existing Dash deprecation warnings only). Exact results are recorded
in verification.json and project-verification.txt. No whitespace
errors; frozen engine/runner diff is empty.

Výsledek běhů je v generované tabulce na začátku reportu. The immutable backlog requires comparison against
T18 at the same cap, assessing both PnL and drawdown; both are unmeasured.
No claim of reduced risk, better PnL or promotion follows from these fixtures.
The coordinator alone publishes snapshots and registers candidates.

Limitations: bounded examples are not a formal proof; deployed sandbox untested;
public-driven refresh can delay replacement in sparse feeds; an outward target
can still cross after the frozen 5ms activation delay if market prices move.
This is no post-only guarantee. D08 uses ordered once-only engine private
increments. No real-data runtime, markout, exposure distribution or drawdown
has been measured. No TRAIN replay, validation/test, submission, network
sharing, push or delegation was performed.

One next test: the coordinator registers these exact committed bytes and
explicit defaults, then authorizes matched TRAIN T20 versus T18/T17 on identical
frozen settings, checking both PnL delta and drawdown together with zero penalty,
cap/reservation accounting, terminal inventory and runtime before any promotion.

### TRAIN skutečný běh

{"candidate": "r1-20261107-121500z-t20-C001", "run": "20261107T125519628183Z-ea8aed8cea8e", "status": "completed", "metrics": {"abs_inventory_q50": 3, "abs_inventory_q68": 4, "abs_inventory_q95": 5, "abs_inventory_q997": 7, "breach_penalty": 0.0, "cash": -18514, "closed_position_cycles": 1633, "drawdown_sampled": 68.0, "fills": 16440, "inventory": 2, "mark_price": 10052.0, "own_fill_events": 16440, "pnl": 1590.0, "pnl_se": 289.26190384081843, "terminal_markout": 20104.0, "traded_volume": 16440}, "runtime": 31.676148830039892}

Účet každého fillu nezávisle rekonstruován: coordinator-verification.json. Srovnání v research/round1_execution_20261107/compare-maker-train.json. Risk tradeoff: nižší PnL a podstatně nižší sampled DD; další test bloková stabilita.
