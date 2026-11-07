# r1-20261107-121500z-t23 — Obchodování ve směru cenového pohybu

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · high. Zpětně doplněno v [attribution.json](../attribution.json): Codex delegates recorded in research/round1_execution_20261107/delegations.*.json.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](handoff.adapter.json) |
| Měření | Čeká |
| Vyhodnocení | Čeká |
| Začlenění | Čeká |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## 1. Hypotéza

Silné pokračování překoná spread a latenci.

Mechanismus: Round 1 campaign T23: Taker momentum. Mechanism and dependencies: D08, S12, S13. Prior sample conclusions are not transferred.

Kritérium před měřením: Předem pevný vstup/výstup/čas držení; delta proti T17 a veškeré fill náklady. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: T17 no-trade; maker variants additionally T18 with identical engine/environment.

DAG: T23; tracking: runner; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

T23.prepare implemented in [strategy.py](strategy.py). The file starts with the
exact D08 core from `a2e80cb036ebbfe071a8400187680461ce1785f2` (SHA-256
`2a65166f0703b90020ad7c8f8e2b1c50159baf5b7f426c532357ff786878e735`), followed by
one `MomentumProbe(BaseStrategy)` with no required constructor arguments. It has
no experiment imports, artifact reads, fitting or private-callback actions.

Fixed mechanistic constructor defaults (not tuned):

| Parameter | Default | Meaning |
| --- | --- | --- |
| `quantity` | 1 lot | Entry IOC size |
| `position_limit` | 20 lots | Core worst-case inventory cap, including pending reservations |
| `sample_us` | 100000 | Minimum elapsed time between sampled evaluations |
| `momentum_us` | 1000000 | Past midpoint lookback |
| `flow_us` | 5000000 | Past market-market signed-volume lookback and warm-up |
| `threshold_ticks` | 2 | Minimum absolute midpoint change |
| `hold_us` | 1000000 | Minimum holding time from first actual entry fill |
| `cooldown_us` | 1000000 | Minimum wait after confirmed flatten or unfilled terminal entry |

Every public callback accumulates only market-market matches: aggressive buys
positive, sells negative. User matches never update this flow or the account.
At most once per 100 ms, sample the current market-only midpoint (or missing) and
cumulative signed volume. Retain at most 52 samples at defaults, including one
predecessor of the five-second cutoff. No callbacks or samples are invented in
gaps. Lookbacks use the latest retained sample timestamp **at or before** each
cutoff; there is no future backfill or exact-grid interpolation. Thus irregular
callbacks can make the baseline older than the nominal horizon. A missing
selected midpoint suppresses entry. Volume needs a full five-second sampled
history; midpoint needs a valid one-second baseline and a current two-sided book.
Equal-time callbacks are processed in feed order; sampling takes the first
eligible callback, not the unknowable final state of that timestamp.

Enter only when the absolute midpoint change is at least two ticks and its sign
agrees with five-second signed flow (strictly positive product). Buy at current
market ask, sell at market bid, IOC. All actions pass through the copied core,
which permits one pending ID here. No fresh entry while inventory is nonzero.
After one second from the first fill, attempt an opposite IOC for current actual
inventory at the opposite market touch. Partial exits and rejected/cancelled exits
retain the exit obligation and retry on a subsequent eligible public callback;
empty opposite liquidity defers the attempt. Exit does not need a two-sided book.
After flatten, cooldown begins at the private fill timestamp. A completely
unfilled entry also waits a full cooldown before retrying. Sampling and absent
callbacks may delay hold/cooldown actions further; no timers send orders.

Private callbacks update core cash/inventory only from per-match fills and update
hold/cooldown state, without sending. EOF drains already pending IOC actions;
there is no forced closing chain from private callbacks. A last-event entry or
missing exit liquidity can leave inventory for the engine's terminal valuation.

[test_strategy.py](test_strategy.py) uses temporary synthetic CSV only and the
actual engine with 5 ms latency, FIFO, fee 0, public depth 20, engine risk
100/1000 and penalty 10000/s. Production engine/runner bytes are unchanged from
`b1048b1`; accounting remains `flat-cold-start-market-history-eof-drain-v1`.
Selected verification: L2 lifecycle histories and L3 controlled delayed-action
failure schedules, plus bounded signal/causality examples. The independent engine
trade ledger checks exact cash, inventory and volume; each callback checks core
reservations, the cap and one pending intention. Quantity 3 (partial fills) and
20 (risk boundary) are **synthetic technical stress settings only**, not candidate
measurements. Entry rejection is injected at the engine risk-check boundary to
exercise recovery with unchanged settings; D08 separately covers natural rejects.

Reproduce from repository root:

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 /home/dev/projects/personal/qminers-templated/.venv/bin/python -m unittest discover -s experiments/r1-20261107-121500z-t23 -p test_strategy.py -v
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 /home/dev/projects/personal/qminers-templated/.venv/bin/python -m unittest discover -s experiments/r1-20261107-121500z-d08 -p test_order_core.py -v
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 /home/dev/projects/personal/qminers-templated/.venv/bin/python -m unittest discover -s tests -p test_replay_windows.py -v
git diff --check
git diff b1048b1 -- simulator experiment_tools experiment.py
```

## 3. Výsledky a rozhodnutí

**T23.prepare technically complete:** 19/19 T23 checks, 20/20 D08 checks and 9/9
existing replay checks pass on Python 3.13.15. The standalone loader and exact
core prefix pass. Covered: long/short threshold and flow sign, warm-up, all
between-sample market trades, user-trade exclusion, flow expiry, holding and
cooldown boundaries, partial entry/exit, no-fill/rejection recovery, empty book,
dense/equal-time callbacks, bounded history, cold start, EOF entry/exit drain and
synthetic suffix invariance both during full execution and at a replay boundary.
See [verification.json](verification.json) and [handoff.adapter.json](handoff.adapter.json).

Při předání této přípravy ještě neproběhlo měření na trhu. Aktuální stav je v generované části nahoře. No original tape, shared D02 economic
artifacts, train replay, validation or test was read/run. No cache restore,
tracker run, candidate registration, network, submission or promotion. S12/S13
signal measurement is unavailable; fixed defaults express the hypothesis only.
Candidate draft and immutable hypothesis are unchanged. Finite fixtures do not
prove general correctness or profitability, and the deployed sandbox is untested.

Next test: after S12/S13 and explicit coordinator authorization, freeze/register
the exact default bytes and measure TRAIN against T17 with all fill costs and
residual inventory reported. No economic replay is authorized by this handoff.
