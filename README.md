# Qminers trading hackathon starter

```
strategies/   template_strategy.py, an empty strategy to copy and fill in; trend_follower.py, a simple working one
data/         sample.csv.gz, a synthetic hour of trending prices to start on; round4_public.csv.gz, the public Round 4 recording; the rounds downloaded from the website go here too (git-ignored)
logs/         simulator output (git-ignored)
simulator/    the exchange simulator package
explorer/     the backtest explorer package
dashboard/    the Round 4 React page (uv run research-dashboard; source in dashboard/web)
evaluate.py   one strategy + one CSV -> one continuous replay
runner/       local HTTP wrapper around the same evaluator
```

## Setup

[uv](https://docs.astral.sh/uv/) is a fast Python package and project manager; install it with `curl -LsSf https://astral.sh/uv/install.sh | sh` (or `pip install uv`).

```bash
uv sync                                        # Python 3.13 and everything else, into .venv
uv run python -m gzip -d data/sample.csv.gz    # the simulator reads plain CSV only; one file at a time, the same for each downloaded round
```

`data/sample.csv.gz` is synthetic and its price trends: one resting order per side, and every few seconds an aggressive order takes part of the touch, after which the quotes keep moving in that direction tick by tick for a few seconds and then give part of the move back. `strategies/trend_follower.py` is a simple trend-following strategy: it sends a one-lot IOC order at the touch in the direction of the trades it has just seen. The rounds are recorded market data and look nothing like the sample.

## Competition at a glance

- Write one Python strategy for a single anonymized instrument replayed from a fixed order-book tape. The tape does not react to your orders.
- Orders use integer tick prices and positive integer quantities. LIMIT and IOC orders follow price-time priority; there are no fees or self-trades.
- Sending, cancelling and modifying an order each take **5 ms**.
- Inventory between **−100 and +100** is penalty-free. Outside that band, the penalty is **10,000 per second**. New orders are rejected when their projected same-side exposure, including resting orders, exceeds **1,000**.
- **PnL = cash + inventory liquidation value − inventory penalty.** Final inventory is valued against available market liquidity, not automatically closed at the midpoint.
- Submissions use **Python 3.13**, one file of at most **1 MiB**, **1 CPU**, **2 GB RAM**, and a **15-minute** limit, with no network access. numpy, pandas, scipy and scikit-learn are available.
- Each round allows **10 submissions**, evaluated one at a time.

## Writing a strategy

`strategies/baseline.py` is the frozen Round 4 baseline: the exact strategy from
the user-supplied Arena submission `78cf565f-352f-466a-9715-01c66cca3fde`
(evaluated submission `8bd0e136-a8b3-4030-abc6-a9d9ddf3a98b`). It includes the
jump rider and keeps all supplied coefficients and settings unchanged.

**All Round 4 public data is TRAIN:** every row is available for analysis,
fitting, tuning and evaluation. There is no validation/test partition, holdout,
walk-forward plan or time cutoff. Historical Round 2/3 split conventions do not
apply to Round 4.

```bash
gzip -dk data/round4_public.csv.gz
uv run python evaluate.py strategies/baseline.py data/round4_public.csv
```

The [full-dataset baseline result](results/baseline-round4.json) processes all
**2,398,520 events** (0.005934–5999.999361 seconds) in one continuous account with
the supplied weights: **PnL 1,096,243.72**, penalty **695.28**, **7,193 filled
orders**, **873,136 lots**, final inventory **+100**. This is one local replay
over the entire TRAIN dataset. The record contains source/data hashes, exchange
settings and completion checks; it is not an organizer submission.

The dashboard loads this receipt and its saved PnL curve from `results/`.
Run `uv run research-dashboard` and open the printed address; the baseline is
selected automatically. New saved results appear on refresh. Historical position
and individual fills are shown only when recorded; this baseline's minimal run
contains the PnL curve and final position.

The saved core, no-FV and no-residual runs are also available in the run list and
comparison charts. Their imported observation receipts preserve the actual
parameter overrides; an unknown completion timestamp stays unknown. The **Rozbor**
tab opens the full offline core analysis, including all 64 jump clusters, from
`analysis/r4-baseline/` on the same dashboard server. No replay is needed to view it.

`strategies/round4_synthesis.py` is the measured local Pareto candidate from the remote
top 20, concept ablations, 24 optimization trials and local parameter checks.
Its full-TRAIN PnL is **1,309,303.69**, maximum drawdown on the saved 1 s curve is
**3,144**, and inventory penalty is **13,699.31**. The exported source is identical
to the evaluated source. See [the receipt](results/synthesis-round4.json),
[observed Pareto frontier](results/synthesis-pareto-round4.csv) and
[selection report](PARETO.md). The [experiment evidence](results/synthesis-research-round4.json)
retains all measured trials; the [Arena receipt](results/synthesis-arena-round4.json)
identifies the submitted source. Generalization is
unmeasured; all public Round 4 rows remain TRAIN.

For the conservative trading follow-up, `strategies/round4_conservative.py`
targets 90 lots: full-TRAIN PnL **1,063,500**, sampled drawdown **2,577**, penalty
**150**. It is another observed local Pareto point. The target is soft: the
measured peak was **200 lots**. See [selection and sensitivity](CONSERVATIVE.md),
[the measured receipt](results/conservative-round4.json) and
[verified Arena submission](results/conservative-arena-round4.json).

A strategy is one `.py` file defining one subclass of `BaseStrategy` (with several, the alphabetically first is used), constructible with no arguments:

```python
from simulator.models import OrderBookSnapshot, OrderRequest, OrderType, PrivateOrderEvent, Side, Trade
from simulator.strategy import BaseStrategy


class MyStrategy(BaseStrategy):
    def on_order_book_change(self, snapshot: OrderBookSnapshot, trades: list[Trade]) -> None:
        """After every market event: the public book and all trades since the previous call."""

    def on_private_order_update(self, event: PrivateOrderEvent) -> None:
        """Every state change of your own orders."""
```

| Call                                                   | Effect                                                         |
| ------------------------------------------------------ | -------------------------------------------------------------- |
| `self.send_order(OrderRequest(side, price, quantity, order_type, client_order_id=None))` | submit; returns the order id (`u000000001`, ...) immediately |
| `self.cancel_order(order_id)`                          | cancel your resting order                                      |
| `self.modify_order(order_id, new_quantity)`            | shrink your resting order                                      |
| `self.now_us()`                                        | simulation time in µs                                          |

`Side.BUY` / `Side.SELL`, `OrderType.LIMIT` / `OrderType.IOC`; prices and quantities are positive integers (prices in ticks).

Submissions run on Python 3.13 with numpy 2.5.4, pandas 3.0.6, scipy 1.18.1 and scikit-learn 1.9.1 available, and are statically checked first: besides the standard library and those packages, import only `simulator.models` and `simulator.strategy.BaseStrategy`. Modules giving system, network, file, threading or introspection access (`os`, `sys`, `io`, `socket`, `subprocess`, `threading`, `importlib`, `inspect`, `gc`, ...), builtins like `open`/`eval`/`exec`/`getattr`/`type`, dunder attributes and `str.format` are rejected.

## Running a backtest

The simplest harness replays the **entire CSV once**, with one continuous account
and the strategy's existing weights. There are no splits, folds, fitting, candidate
registration or round-specific paths:

```bash
uv run python evaluate.py strategies/trend_follower.py data/sample.csv
# Optional: choose a new output directory and include explorer logs
uv run python evaluate.py strategies/trend_follower.py data/sample.csv --output logs/example --logs
```

The default output is a new directory under `logs/evaluations/` containing
`result.json`, `metadata.json` and `pnl.csv`. The command prints the metrics and
output path. Existing output directories are never overwritten. The same exchange
rules, 5 ms latency and inventory limits apply as in `exchange-simulator`.

For uploads, start the local server with the CSV to evaluate:

```bash
uv run python runner/service.py --data data/sample.csv
curl --fail-with-body http://127.0.0.1:8765/health
curl --fail-with-body --max-time 910 http://127.0.0.1:8765/evaluate \
  -H 'Content-Type: text/x-python' --data-binary @strategies/trend_follower.py
```

`POST /evaluate` waits for one replay and returns `{status, job, metrics, output,
runtime_seconds}`. Each upload retains its source, stdout, stderr, response and
the three result files under `logs/evaluator/<job>/`. Only one evaluation runs at
a time; another upload receives HTTP 409. Uploads are limited to 1 MiB and each
replay to 900 seconds; a failed or timed-out replay returns HTTP 500 and releases
the slot. `--port` and `--output` change the server's port and result root.

The HTTP server binds loopback and executes trusted Python with your local user
permissions; it does not provide the organizer's submission sandbox.

Run the harness checks with `uv run python -m unittest discover -s tests -v`.

The original simulator CLI is also available:

```bash
uv run exchange-simulator --strategy strategies/trend_follower.py --backtest data/sample.csv --log-dir logs/sample --progress
```

`logs/sample/result.json` holds the outcome (`pnl`, `cash`, `inventory`, `mark_price`, `breach_penalty`, `traded_volume`, `fills`, `pnl_se`, time-weighted quantiles of `|inventory|`) and `pnl.csv` the PnL sampled every second. Without `--no-logs` the directory also gets `run.jsonl`, `events.csv`, `book_deltas.csv` and `trades.csv`, several hundred MB per full round. Use `--no-logs` when you only need the result and the PnL curve; it is much faster. `--public-depth N` (default 20) sets how many ticks of the book you see.

## Exploring a backtest

```bash
uv run backtest-explorer --log-dir logs/sample     # http://127.0.0.1:8050, --port to change
```

A Dash app over a full-logs run (not `--no-logs`): best bid/ask with your fills marked, your PnL over time, the reconstructed order book at any clicked time, and the event log.

## How the exchange works

**One instrument, replayed.** Each CSV row is a market participant's action:

```
Time,Operation,OrderId,Side,Volume,Price,Lifespan
0.003823,Insert,1000001,B,43,9999,G
```

`Time` in seconds; `Operation` is `Insert` or `Cancel` (of `OrderId`); `Side` `B`/`A`; `Lifespan` `G` = resting limit order, `F` = immediate-or-cancel. The tape is fixed and does not react to you; your orders only add to and take from the book it builds.

**Matching.** Price-time priority. An incoming order (market or yours) matches against the opposite side while prices cross, each fill at the resting (maker) order's price; a LIMIT residual rests at the back of its price level, an IOC residual is cancelled. Market orders can trade with yours; your orders never trade with each other. No fees.

**Latency.** Every `send_order`, `cancel_order` and `modify_order` takes effect at $t + 5\text{ms}$, where $t$ is the simulation time at which you call it: it is applied just before the first market event with timestamp $\ge t + 5\text{ms}$, so the book may have moved by then. An order you place is therefore never filled within 5 ms, and a cancel can lose the race against a fill.

**Feeds.**
- `on_order_book_change` fires after every market event, with a snapshot of every individual order (id, side, price, quantity, `owner` `"market"`/`"user"`) within `public_depth` ticks of the best price on each side, and the list of trades (market-vs-market included) since the previous call. Fills caused by your own order activating appear in the next call's `trades`.
- `on_private_order_update` fires synchronously for your orders: `ACCEPTED`, then one `PARTIALLY_FILLED`/`FILLED` per match (`fill_price`, `filled_quantity`, `remaining_quantity`), `CANCELED` (your cancel, or an IOC residual), `MODIFIED`, or `REJECTED`. Cancelling anything but your own resting order, or a modify that doesn't shrink it, is `REJECTED`; a modify of an unknown id is silently ignored.

**Limits and scoring.** With inventory $I$ (signed), resting same-side quantity $R$ and order quantity $q$ ($s = \pm 1$ for buy/sell):

$$|I + s (R + q)| > 1000 \Rightarrow \text{order REJECTED at acceptance}$$

$$\text{penalty} = 10{,}000 \cdot \int \mathbb{1}\big[|I(t)| > 100\big] dt \quad (\$ \text{ per second})$$

$$\text{PnL} = \text{cash} + \text{markout}(I) - \text{penalty}$$

$\text{markout}(I)$ is the cash from liquidating $I$ against the resting *market* orders on the opposite side, best price outwards (volume beyond the book at the last swept price, or at the last traded price if that side is empty). It is computed at the end and every second for `pnl.csv` and `pnl_se`.
