# Hackathon development workflow

This preserves the technical guide used during the hackathon. Its references to the current round, locked datasets and active candidates describe the Round 3 research checkout; consult the archived round evidence before reproducing historical work. The [main README](../README.md) tells the retrospective story.


For research, consult the [key findings](../experiments/KEY_FINDINGS.cs.md), [active models](../experiments/README.md#aktivní-modely) and [default walk-forward evaluator](../experiments/WALK_FORWARD.cs.md). Historical experiments remain in the catalog archive. See [archive cleanup and restoration](../docs/ROUND1_ARCHIVE.cs.md).

**Start with [CORE_KNOWLEDGE.md](../CORE_KNOWLEDGE.md)** for essential competition rules, exchange mechanics, submission limits and known discrepancies.

**For strategy research, start with the [experiment and strategy index](../experiments/README.md).** Every experiment has a report with its hypothesis, mechanism and measured results under `experiments/` on `main`; demonstrated contributions also enter `strategies/`. Agents follow [AGENTS.md](../AGENTS.md), the [toolbox](../CORE-KNOWLEDGE-AGENTIC.md#toolbox) and the local [market-experiment skill](../skills/market-experiment/SKILL.md).

For the local results-to-next-idea loop: `experiment.py focus` (baselines and paired screening), `experiment.py explain <run>` (PnL by source), `tools/signal_lab.py` (feature screening), `experiment.py idea` (draft from a measured parent) and `experiment.py try` (register, run, compare, record in one step). See the [short iteration guide](../experiments/ITERATION.cs.md).

```
strategies/   standalone strategies and starter examples; see the index for evidence and known issues
              market_maker.py, a passive quoter joining the touch, skewed by inventory
              as_market_maker.py, Avellaneda-Stoikov quoting with online volatility and a markout-driven adverse-selection gate
              signal_taker.py, cost-gated IOC taker on a mean-reversion / momentum / microprice forecast
tools/        compare.py, backtests strategies x data files x parameter grids in parallel, ranked by pnl and pnl/se
              markouts.py, what the mid did 0.1 s, 1 s, ... after each of your fills, from a full-logs run
experiments/  central index, report template and reproducible archives of all attempts
skills/       repository-local agent research workflow
data/         round3.csv.gz (current) and downloaded round inputs; archive/ holds the superseded Round 1 and 2 tapes
logs/         simulator output (git-ignored)
simulator/    the exchange simulator package
explorer/     the backtest explorer package
```

## Setup

[uv](https://docs.astral.sh/uv/) is a fast Python package and project manager; install it with `curl -LsSf https://astral.sh/uv/install.sh | sh` (or `pip install uv`).

```bash
uv sync                                        # Python 3.13 and everything else, into .venv
gzip -dk data/round3.csv.gz                     # retain the archive; simulator reads plain CSV
```

The current input is the Round 3 public tape `data/round3.csv.gz` (2,412,805 events, 100 minutes), supplied by Matyas on November 8, 2026. **[Round 3 splits are locked](../experiments/ROUND3_SPLITS.cs.md): train before 3600 s, validation 3600–4800 s, test from 4800 s. Use the experiment runner; do not inspect/backtest the full tape while the test is reserved.** The Round 1 and Round 2 tapes are archived as `data/archive/round{1,2}_ARCHIVED_DO_NOT_USE.csv.gz`; don't use them for new work. See [CORE_KNOWLEDGE.md](../CORE_KNOWLEDGE.md) for file hashes and historical dataset details. `strategies/archive/round1/trend_follower.py` is a simple trend-following example with a known order-lifecycle issue documented in the core knowledge; it is not a validated baseline. Official rounds use recorded market data.

## Generating event tapes and training snapshots

For causal event features, compact agent-readable cases and explicit pattern
entry/recovery/timeout rules, use the [tape toolbox](../tools/tape_toolbox.md).
It complements the one-second quant overview and keeps future outcomes separate.

For historical reproduction of the Round 1 execution stress tapes, use the archived input below. This is a reproduction example, not authorization for a new experiment:

```bash
uv run python -m tools.generate_event_tapes --input data/archive/round1_ARCHIVED_DO_NOT_USE.csv.gz \
  --start 60 --end 660 --out-dir data/event_stress
```

This creates separate baseline, faster, thinner-liquidity and larger-IOC tapes
from a training window, with reconstructed starting queues and a provenance
manifest. See [the usage and replay instructions](../tools/event_tapes.md).
These are related stress cases, not independent synthetic markets.

Use `uv run python data/generate_snapshots.py --input data/round3.csv.gz --out-dir data/lob_synthetic`
to reconstruct train-only L2 snapshots and generate augmented copies. See
[data/README.md](../data/README.md) for parameters and output format. These ML samples
are not Insert/Cancel tapes for simulator backtests; the default exclusive cutoff
is 3600 seconds for the locked Round 3 training split.

## Using the my-quant knowledge base

The adjacent `../my-quant` checkout provides curated trading research, the
executable training lab, implemented/tested policy evidence and deterministic
mock data. It is an on-demand local interface: **no server needs to be started
and this repository does not need to vendor it**. Use an absolute entrypoint so
that it also works when the caller is not in this repository's root:

```bash
KB=$(realpath ../my-quant)   # or your checkout path
python3 "$KB/kb.py" doctor   # check availability and lab imports
python3 "$KB/kb.py" brief    # read this before research or strategy changes
python3 "$KB/kb.py" search "queue imbalance" --scope wiki --limit 5
python3 "$KB/kb.py" read wiki/analyses/model-guide.md --lines 120
python3 "$KB/kb.py" methods  # live policies plus measured-example caveats
python3 "$KB/kb.py" mock --seed 1000 --steps 12 --out /tmp/my-quant-mock.json
```

Search results and report paths are relative to `$KB`. `catalog --scope wiki`
and `catalog --scope lab` enumerate available resources. Add `--json` to
`catalog`, `search`, `read` or `methods` for structured output; their default
output is concise text. Read the full integration contract with
`python3 "$KB/kb.py" read wiki/analyses/agent-interface.md`. A committed small
fixture is at `$KB/training/data/mock-synthetic.json`; additional exports must
go to an explicit consumer-owned output path. Treat the my-quant checkout as
read-only, especially its immutable `raw/` sources.

Use the workflow **brief → search/read → methods → experiment locally**. A
my-quant backtest or unit test is evidence only for its own simulator and data.
Its mock books are not Algo Arena CSV files, and its policy API is not the
`BaseStrategy` API documented below. Do not import `my-quant` from a submitted
strategy: use it during research, implement the candidate against this
repository's public models, and validate it with this simulator. Preserve the
my-quant evidence labels and holdout restrictions; synthetic or unit-tested
results are not evidence of real-market profitability or an official Arena
round score. Repository source and official rules take precedence for current
Qminers execution behavior.

## Writing a strategy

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

## Submitting a strategy

```bash
python3 submit_strategy.py strategies/hybrid_mm_hb5.py
```

Paste your arena bearer token at the hidden prompt, or set `QMINERS_TOKEN` in
your environment for unattended use. Get the token from an authenticated arena
request in your browser's developer tools; do not commit it to the repository.
The script uses only the Python standard library. It requests a fresh upload
URL, uploads the file, then queues an evaluation and prints the API response.
This queues a normal evaluation; it does not mark it as your final submission.
If a request fails or times out, check the arena dashboard before retrying to
avoid queuing a duplicate evaluation.

## Running a backtest

```bash
uv run --no-sync python experiment.py run --config experiments/configs/<candidate-id>.json
```

First register your hypothesis/candidate using the [workflow](../experiments/WORKFLOW.cs.md). The runner returns a new run ID, stores immutable inputs/results in `experiments/runs/<run-id>/`, and writes full local logs plus `pnl.csv` to `logs/experiments/<run-id>/`. PnL includes cash, terminal inventory markout and penalties. The underlying `exchange-simulator` CLI can replay a whole tape, so use the runner's five expanding walk-forward folds inside the current round's locked train segment (Round 3). Single-window train/check reproduction requires `--legacy-replay`; validation and final are separate frozen-candidate confirmations.

Walk-forward folds are independent. Each starts a fresh strategy, engine and
account and is reseeded, so on Linux the worker runs them in parallel (one
forked process per fold, up to the CPU count). The published records are
byte-identical to sequential execution. Set `QMINERS_FOLD_JOBS=1` to run folds
sequentially, for example inside a sweep that already uses every core.

## Optional native backtests

Build the local Cython/C++ accelerator once (requires a C and C++ compiler):

```bash
uv run --extra native python build_native.py
```

The usual simulator commands and Python callers then use the compiled engine.
The unchanged stock trend follower also uses a native callback. Strategy files
remain standalone Python submissions. Other strategies keep their Python
callbacks, so their speedup depends on the workload.
Debug logging and wrapped callbacks retain the full public snapshot feed.

Set `QMINERS_PYTHON=1` to run the Python reference. Changes to accelerator source
files invalidate the build and select the reference until you rebuild.

Compiled extensions are cached in `~/.cache/qminers-native/` (or
`$XDG_CACHE_HOME`), keyed by the SHA-256 of every accelerator source plus the
Python, Cython, NumPy, setuptools and compiler versions and flags. A rebuild with
an unchanged key copies the cached binaries in about 0.3 s instead of recompiling
for about 25 s. The runner rebuilds each captured run tree, so every runner
run gets this saving. Parallel builds of the same key wait for a single compile.
Any source or toolchain change produces a new key, which triggers a full
compile. The cache keeps the 8 most recently used builds. Set
`QMINERS_NATIVE_CACHE=<dir>` to move it, or `QMINERS_NATIVE_CACHE=off` to always
compile.
Measure replay time in separate processes and check matching results:

```bash
uv run python benchmark_backtest.py --backtest data/round3.csv --repeats 3 --trace
```

The benchmark compares all result fields and the complete PnL curve, optionally
hashes every public/private callback and trade, and fails below a 5× speedup.
On the 4,411,336-event Round 1 tape (now archived), three repetitions measured a median
**19.30 → 3.52 seconds end to end (5.48×)** for the unchanged trend follower.
Every run matched the Python result fields, PnL curve and replay counters.
The earlier two-million-event tape measured **9.21 → 1.71 seconds (5.37×)**;
its complete public/private callback and trade trace also matched the reference.
[Recorded timings, configuration, and input/source hashes](../benchmarks/trend_follower.json)
make the measurement reproducible; other strategies and logging modes can differ.

To compare strategies or sweep a strategy's `params` dataclass over every data file at once:

```bash
uv run python tools/compare.py -s strategies/*.py -d data/*.csv
uv run python tools/compare.py -s strategies/archive/round1/market_maker.py -d data/*.csv --set edge=1,2,3 --set flow_skew=0,0.5
```

For an out-of-sample check, tune on a prefix of the tape and add `--after SECONDS` on the full tape: it reports the PnL earned after that point only.

## Exploring a backtest

```bash
uv run --no-sync backtest-explorer --log-dir logs/experiments/<run-id>  # http://127.0.0.1:8050
```

A Dash app over a full-logs run (not `--no-logs`): best bid/ask with your fills marked, your PnL over time, the reconstructed order book at any clicked time, and the event log.

## Research dashboard

```bash
uv run --no-sync research-dashboard  # http://127.0.0.1:8051
# Run logs from another checkout/worktree:
uv run --no-sync research-dashboard --logs-root /path/to/other-checkout/logs
```

A read-only view over registered experiment runs, with four tabs:

- **Trh × PnL**: the market mid, the PnL and position of up to eight selected runs, and one per-block micro metric (flow, OFI, imbalance, spread or volume), all on one zoomable time axis. A summary table above the chart separates whole-dataset PnL, split PnL and, while zoomed, the visible window's PnL. Whole-dataset totals come from explicitly saved historical audits matched to the dataset, frozen strategy, parameters and seed; missing totals stay missing, and split results are never summed as a substitute. Shaded blocks are moves of at least 2σ. Below 30 minutes of zoom, the first run's fills appear on the price.
- **Bloky**: 1, 5 or 15 minute blocks with Δmid, momentum (the previous block's Δmid), range, volatility, spread, imbalance, flow, OFI and volume, plus each run's block PnL, fills and position. A scatter of Δmid against block PnL shows directional exposure.
- **Srovnání**: all metrics side by side, with Δ against the first selected run, comparability checks and only the parameters that differ.
- **Hypotézy**: experiments and their reports.

Remote HTTP upload receipts show the reported fold and aggregate metrics after checking the saved response, scored schedule and uploaded source hash. They carry a provenance warning: the API does not export the worker environment, fit records or curve files. They remain excluded from verified comparisons; missing curves are not reconstructed from aggregate totals.

Market data comes from a precomputed, hash-pinned 1 s grid, never from the raw tape at request time. Rebuild it with `uv run python -m dashboard.build_market --dataset <sha> --through train`, then register the printed hash in `dashboard/market.py`. Round rules allow charts on train only, so each grid stops at the end of train. The test split is never sampled.

The UI is React + shadcn/ui + ECharts in `dashboard/web`. The built bundle in `dashboard/static` is committed, so Node is needed only to change the UI: `cd dashboard/web && pnpm install && pnpm build`. Use `pnpm dev` for hot reload against a running dashboard.

## Public-market stress charts

The [ten-chart backtesting suite](../tools/backtest_suite.md) contains reproducible public futures and equity event tapes, usage instructions, and conversion limitations.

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
