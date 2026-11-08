# Qminers Arena — CORE KNOWLEDGE and Deep Research Brief

Standalone context for a person or research model: data, simulator, strategy API, evaluation, rules, and research questions. The entire document can be shared without the other files; links provide access to supporting details. Read before development, experiments, or submission.

**Verified on November 7, 2026 against revision `d489cd6152e4f4fc395faef66dcad295ed887d8b`.** The data profile applies only to the stated SHA-256. This document provides context and a proposed research workflow; it does not report a proven profitable strategy.

## Current data — Round 3, November 8, 2026

- Matyas supplied a signed organizer R2 download (`backtests/public/1986cadb-e116-4447-bc2e-68ff66829bc0/round3_public.csv`, signed 00:00:03 UTC, valid one hour) as the Round 3 public input. It was saved byte-for-byte as `data/round3.csv` (git-ignored); the versioned file is `data/round3.csv.gz`, made with `gzip -9 -n` (20 MB), SHA-256 `9709d7e20406524a39389ce6a44b7635f181c1e18d06db94118eb9acb518f100`. Decompress with `gzip -dk data/round3.csv.gz`.
- Plain CSV: 2 412 805 data rows, SHA-256 `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`, first `Time` 0.001095 s, last 5999.994333 s (100 minutes, same length as Round 2). Header matches the Arena schema (CRLF, like Round 2) and `Time` is non-decreasing. Import read metadata/integrity and per-segment counts only, plus a 2-head/2-tail-row download sanity print; no market analysis or strategy evaluation.
- **Round 3 registered and locked:** [manifest](experiments/datasets/1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15.json), [rationale/access policy](experiments/ROUND3_SPLITS.cs.md). Train `[0.001095,3600)`, validation `[3600,4800)`, reserved test `[4800,5999.994334)` seconds (60/20/20 minutes, the Round 2 boundaries). Use the runner; do not run full-tape analysis or backtests while the test is reserved.
- **Server evaluation tape differs from the downloadable file (verified 2026-11-08 00:40 UTC):** `GET /api/rounds/current` `publicBacktestFileUrl` returns exactly `1021586b…` (6000 s), but the R3 PUBLIC evaluation result zip of joint6 (evaluation `001f2109…`) has a 1 s PnL curve to 11999.99 s with mark price 10034. A local continuous replay of the identical joint6 source on the file's train prefix differs from the server curve from t = 1 s (local −760, server −100), at public depths 5/10/20/40/1000. The server scores on an unpublished 12000 s tape; engine settings in its `metadata.json` (5 ms, 100/1000, 10000/s) match the CLI. Local results therefore do not predict public scores exactly. [Evidence](experiments/r3-20261108-001600z-jump-guard/server-test/local_vs_server_joint6_train.txt).
- Overlap with Rounds 1/2 was not examined. Round 2 findings and fitted coefficients are hypotheses for Round 3, not evidence; re-measure on Round 3 train.

## Previous data — Round 2, November 7, 2026 (archived, do not use for new work)

- **Archived during Round 3 import:** `data/round2.csv.gz` was renamed to `data/archive/round2_ARCHIVED_DO_NOT_USE.csv.gz` (same bytes and hash). Historical reports, strategies and runner records below still cite `data/round2.csv(.gz)`; that path now means the archive. Restore the runner cache with `experiment.py cache --dataset 88ff641e… --file data/archive/round2_ARCHIVED_DO_NOT_USE.csv.gz` only to reproduce those records.

- Matyas supplied a signed organizer R2 download (`backtests/public/b37ca084-2486-4ea5-bf65-c8cf910bb741/round2_public.csv`, signed 18:15:55 UTC, valid one hour) as the Round 2 public input. It was saved byte-for-byte as `data/round2.csv` (git-ignored); the versioned file is `data/round2.csv.gz`, made with `gzip -9 -n` (18 MB), SHA-256 `def3c12fc72316da991c1b6ef08542b6146ffba7fe9cc1efb2656c1e2a0e8253`. Decompress with `gzip -dk data/round2.csv.gz`.
- Plain CSV: 2 193 064 data rows, SHA-256 `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, first `Time` 0.000067 s, last 5999.996013 s (100 minutes, half the Round 1 duration). Header matches the Arena schema and `Time` is non-decreasing. Import read metadata/integrity only, plus a 3-head/2-tail-row download sanity print; no market analysis or strategy evaluation.
- **Round 2 registered and locked (original partition; subsequently exposed):** [manifest](experiments/datasets/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.json), [rationale/access policy](experiments/ROUND2_SPLITS.cs.md). Train `[0.000067,3600)`, validation `[3600,4800)`, reserved test `[4800,5999.996014)` seconds (60/20/20 minutes, the Round 1 proportions). **Exposure update, 18:43 UTC:** the user explicitly requested full continuous HB5/V/G replays; all three processed every event, with original weights and no resets. The entire tape including validation/test is now explored development evidence, not an untouched holdout. [Original results, commands, source/data hashes and full-event verification](experiments/r2-20261107-183000z-top-three/README.md#full-round-2-outcome-2026-11-07-1843-utc); [current access/exposure policy](experiments/ROUND2_SPLITS.cs.md). The immutable manifest retains the initial boundaries/exposure declaration.
- Overlap with Round 1 or the earlier sample was not examined. Round 1 findings are hypotheses for Round 2, not evidence; re-measure on Round 2 train.

## Previous data — Round 1, November 7, 2026 (archived, do not use for new work)

- **Archived during Round 2 import:** `data/round1.csv.gz` was renamed to `data/archive/round1_ARCHIVED_DO_NOT_USE.csv.gz` (same bytes and hash). Historical reports and runner records below still cite `data/round1.csv(.gz)`; that path now means the archive. Restore the runner cache with `experiment.py cache --dataset 362e8208… --file data/archive/round1_ARCHIVED_DO_NOT_USE.csv.gz` only to reproduce those records.

- Matyas supplied `~/Downloads/round1.csv` as the new Round 1 input. It is copied byte-for-byte to `data/round1.csv`; the download is preserved. Its dashboard origin has not been independently verified.
- The versioned file is `data/round1.csv.gz` (36 332 583 bytes), SHA-256 `7546b737c03c858705c29e65e6c880c1f12fbe63ab65a46b3b0ee057d41d6b6d`. Decompress with `gzip -dk data/round1.csv.gz` to retain the archive.
- Plain CSV: 161 219 988 bytes, 4 411 336 data rows, SHA-256 `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`. Header matches the Arena schema. The copied CSV and decompressed archive were verified against the download by SHA-256; no strategy evaluation or market analysis was performed during import.
- Both previous `data/sample.csv` and `data/sample.csv.gz` were removed from the working tree. Their history and research records remain available. The sample statistics, old audit results and locked splits below describe the previous dataset, **not Round 1, 2 or 3**.
- **Round 1 registered and locked:** [manifest](experiments/datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json), [rationale/access policy](experiments/ROUND1_SPLITS.cs.md). Train `[0.008661,7200)`, validation `[7200,9600)`, reserved test `[9600,11999.999026)` seconds. Initial split selection used duration/metadata only. Keep the immutable manifest and boundaries; use the runner and do not start new full-round analysis.
- **Verified exposure correction, 7 November 2026:** historical receipts preserved by `c7aeb3f` identify this exact CSV SHA-256, successful completion and last market event `11999999025` µs. Captured code runs the baseline and hindsight policy without window bounds and reads future quote history. This establishes prior full-tape economic access, including the reserved test; `initial_exposure: uninspected` in the original registration is a historical declaration, not the current evidence status. The tail cannot establish untouched holdout performance. The audit inspected provenance/source metadata, without rerunning the tail or reading its economic metrics. See [source-linked exposure audit](research/experiment_alignment_20261107/exposure-audit.json) and [unified experiment audit](research/experiment_alignment_20261107/REPORT.cs.md). New independent validation requires new uninspected data; rerunning or relabeling this tape cannot supply it.

- **Later access disclosure, found in the 7 November experiment review:** archived branch `origin/experiments/finalization-09-12-20261107` at `b4bddcb49484a7be420e79ad054beb7d9eeb32d6` reports whole-tape economic inspection of this exact Round 1 CSV hash. The [executable hindsight report, measured-result and decision sections](https://github.com/olexamatej/qminers-templated/blob/b4bddcb49484a7be420e79ad054beb7d9eeb32d6/experiments/r1-20261107-122133z-executable-hindsight/README.md) uses future quotes through 11999.999025 s; the [static bound report, mechanism/results sections](https://github.com/olexamatej/qminers-templated/blob/b4bddcb49484a7be420e79ad054beb7d9eeb32d6/experiments/r1-20261107-121554z-pnl-bound/README.md) also explicitly inspects the full tape. This supersedes metadata-only access as a description of all known workflows. The locked boundaries and original manifest stay unchanged, but team-wide unseen validation/test status cannot be certified. Information sharing between researchers remains unknown; this does not prove the train strategies used future information. See the [evaluation and source inventory](research/experiment_evaluation_20261107/REPORT.md). This review read existing reports only and did not execute the oracle or replay the suffix.

- **Public artifact exposure, 7 November 2026:** the user-requested [Round 1 Live Screen](https://claude.ai/artifact/BsvMM3h2WtDUmcDYNRjUi8) publishes a full-duration sampled price path and whole-tape statistics. Its 4,411,336 events and 12,000-second duration are consistent with this input, but no CSV hash is supplied. Reading the artifact exposed its path in this review; no local suffix replay or fitting followed. Preserve the locked boundaries and existing exposure disclosures. See the [archived source and assessment](research/published_round1_20261107/README.md).

## Previous data — 7. 11. 2026, commit 13bf260

- Týmový commit `13bf260` **nahradil** `data/sample.csv.gz`: nyní 2 000 000 eventů, čas 0,027441–5749,896405 s, gzip SHA-256 `adc91a0e8d02003c421f26b215069a7893f355d5ffc37a408ee6fcee31688b7f`.
- Není to původní syntetický starter s 53 758 řádky. Zdroj stažení, round a reálný/generovaný původ nového souboru nejsou v commitu doložené; **neodvozovat je z názvu sample**. Starý README popis a staré audit/split manifesty platí pro původní hash.
- [Recheck nových dat](research/data_recheck_20261107/REPORT.cs.md) a [HTML](research/data_recheck_20261107/overview.html) ověřují matching proti lokálnímu enginu. Pevná trendová sonda při 5 ms ztrácí ve všech časových blocích; výsledky původního starteru nelze přenášet. Jde o lokální výzkum, nikoli oficiální pravidla nebo private skóre.

Historical sample splits and immutable experiment records: [runner workflow](experiments/WORKFLOW.cs.md). The last block of that already explored sample is `check`. Round 2 retains its original partition above, but all segments are now economically exposed. Current Round 3 uses its own reserved test above.

## 1. Context at a glance

- Trading involves **one anonymized instrument**. We observe orders and trades, without the asset name, fundamentals, or news.
- Input is a chronological CSV stream of other participants' instructions: **Insert/Cancel**, with integer prices in ticks and integer quantities in lots. It contains neither OHLCV bars nor ready-made book snapshots.
- The simulator builds an order book with **price-time/FIFO priority**. Our orders join the book and can trade with market orders. The future input stream does not react to us.
- After each market event, we receive individual orders within **20 ticks on each side**, plus trades since the previous callback. Separate private updates describe our own orders.
- Send, cancel, and modify all have **5 ms latency**. There are no fees; costs still include the spread, adverse selection, price movement during latency, and inventory markout.
- **Inventory from −100 to +100 inclusive incurs no penalty.** Outside that band, the penalty is 10 000 monetary units per second. Orders are also checked against a potential position limit of ±1000.
- The objective for one run is `PnL = cash + markout(inventory) − penalty`. Markout uses available market orders across price levels rather than the midpoint.
- Public data and public evaluation support development/validation; competition scores come from a **private backtest**. Each round allows 10 submissions, with one evaluation at a time.
- The previous `data/sample.csv.gz` contained **2 000 000 events spanning approximately 95.8 minutes**. The README/PDF description of a synthetic hour with 53 758 rows refers to an older sample; the new file's provenance is undocumented.

## 2. Sources, verification, and scope

| Source | Information used | Verification status |
| --- | --- | --- |
| [Getting Started PDF](docs/Algo%20Trade%20Arena%20Getting%20Started.pdf) | Setup, CSV, matching, feeds, latency, limits, sandbox, and explorer | Text of all 51 pages reviewed; references use PDF page numbers |
| `docs/rules.md` (local, untracked summary) | Local summary of PDF restrictions | Reviewed locally; a secondary summary rather than an independent source of rules |
| [README.md](README.md), [pyproject.toml](pyproject.toml) | CLI, environment, packages, and local knowledge base | Compared with the implementation |
| [simulator/simulator.py](simulator/simulator.py) | Parser, event loop, book, matching, risk, accounting, and logs | Source reviewed; small probes executed for timing, end-of-tape behavior, and fill counting |
| [models.py](simulator/models.py), [strategy.py](simulator/strategy.py), [main.py](simulator/main.py) | Data types, public API, loader, and CLI configuration | Sources reviewed |
| [Strategies](strategies/), [explorer loader](explorer/data/loader.py), [submission CLI](submit_strategy.py) | Baselines, outputs, and submission | Sources reviewed; trend follower bug confirmed with a probe |
| [Dashboard Info](https://arena.qminers.com/dashboard/info) | History requirements, limits, scoring, and schedule | Carried over from the previous CORE KNOWLEDGE: full text supplied by the user on November 7, 2026; the authenticated page was not independently verified here |
| [Round 1 Live Screen](https://claude.ai/artifact/BsvMM3h2WtDUmcDYNRjUi8) | Public market summaries and dated score snapshot | Served source reviewed and [archived](research/published_round1_20261107/source.html) on November 7, 2026; branded Qminers/Matfyz, but authorship, dataset hash and calculation pipeline are not independently verified. See section 16 |
| [my-quant wiki](https://github.com/olexamatej/my-quant/wiki) | General quantitative research and methodology | Online wiki could not be loaded; local `wiki/index.md`, `agent-interface`, `arena-technical-rules`, `data-and-simulator-selection`, and the Arena entity page were read through `kb.py` |

PDF SHA-256: `e0c145376b08d27b3185b406d3d6014bd433d3c8aeb73e918b525ec7743634d8`.

**Distinguish three layers:** official organizer statements, observed local implementation behavior, and research hypotheses. The PDF states that the simulator is the same as the scoring simulator (p. 5); equivalence with the currently deployed server has not been verified. Small probes do not constitute a comprehensive matching-engine test suite. Existing `tests/test_submit_strategy.py` tests cover the submission CLI with mocked networking, not trading performance or the server sandbox.

## 3. Repository map and reproducible execution

| Path | Purpose |
| --- | --- |
| `data/` | Market CSV files; `round3.csv.gz` (current) and `archive/round{1,2}_ARCHIVED_DO_NOT_USE.csv.gz` (superseded) are versioned, while plain/downloaded CSVs are git-ignored |
| `strategies/template_strategy.py` | Empty `BaseStrategy` template for a new strategy |
| `strategies/trend_follower.py` | One-lot IOC baseline driven by signed trade flow; has a known bug, see §12 |
| `simulator/simulator.py` | `OrderBook`, `ExchangeSimulator`, `SimulationConfig`, parser, and loggers |
| `simulator/models.py` | `Side`, `OrderType`, request, snapshot, private event, trade, and result |
| `simulator/main.py` | Loader and CLI with the local competition risk/latency constants |
| `explorer/` | Dash application for the full logs of one run |
| `submit_strategy.py` | Uploads one `.py` file and queues an evaluation through the Arena API |
| `logs/` | Git-ignored results; use a new directory for each experiment |

Python must be **3.13** (`>=3.13,<3.14`). `uv sync` prepares `.venv`. Allowed scientific package versions according to README/pyproject: numpy **2.5.4**, pandas **3.0.6**, scipy **1.18.1**, scikit-learn **1.9.1**. A package installed for the explorer or simulator is not necessarily allowed in a submission.

```bash
uv sync

# Preserve the versioned .gz and refuse to overwrite an existing CSV.
python3 - <<'PY'
import gzip
import shutil
with gzip.open('data/round3.csv.gz', 'rb') as source:
    with open('data/round3.csv', 'xb') as target:
        shutil.copyfileobj(source, target)
PY

# Register a hypothesis/candidate through the experiment workflow first.
# Default development stays on locked train; the user-authorized full replay is recorded above.
uv run --no-sync python experiment.py run \
  --config experiments/configs/<candidate-id>.json --split train
uv run --no-sync backtest-explorer --log-dir logs/experiments/<run-id>
```

No strategy backtest was executed during the Round 1, 2 or 3 import or split locking.

**Direct engine use requires care:** `SimulationConfig()` defaults to 5 ms/20 ticks, but has no position limits or nonzero penalty configured. The CLI in `main.py` supplies 100/1000/10 000. A custom research harness must explicitly use those values to evaluate the same environment.

## 4. Exact data format

### 4.1 CSV schema and parser

Schema example from PDF p. 18; the second row cancels a specific order:

```csv
Time,Operation,OrderId,Side,Volume,Price,Lifespan
0.003823,Insert,1000001,B,43,9999,G
0.491183,Cancel,1000001,,,,
```

| Column | Meaning and processing |
| --- | --- |
| `Time` | Simulation seconds; the parser uses `int(round(float(Time) * 1_000_000))`; internal time is in microseconds |
| `Operation` | Exactly `Insert` or `Cancel`; any other operation raises an error |
| `OrderId` | Order ID preserved as a string; **not a trader identity** |
| `Side` | For Insert, `B` = buy and `A` = sell; ignored for Cancel |
| `Volume` | For Insert, a positive integer order quantity in lots; not necessarily executed volume |
| `Price` | For Insert, a positive integer limit price in ticks |
| `Lifespan` | `F` = IOC, `G` = LIMIT; the implementation also treats a missing column/other value as LIMIT, which does not justify generating nonstandard data |

The headers `Time,Operation,OrderId,Side,Volume,Price` must exist. Cancel requires time, operation, and ID; other fields may be empty. Unknown market Cancel IDs are ignored. The tape has no separate `Modify` or `Trade` rows; trades arise from matching.

The simulator streams **plain CSV** and preserves row order. It does not automatically sort timestamps or validate whole-file monotonicity. Row order matters for equal timestamps; a public callback follows each row. The strategy callback does not receive raw CSV rows; it receives the resulting book and trades.

### 4.2 Previous sample file — historical measurements, not Round 1

The previous sample gzip CSV was read to inspect its schema and compute the following aggregates. No strategy tuning was performed on it. Any later claim of an unseen holdout must disclose this prior inspection scope.

| Property of `data/sample.csv.gz` | Observed value |
| --- | --- |
| File update | Commit `13bf260` — `chore(data): update sample dataset` |
| Compressed size | 16 009 314 bytes |
| Compressed file SHA-256 | `adc91a0e8d02003c421f26b215069a7893f355d5ffc37a408ee6fcee31688b7f` |
| Data rows excluding header | **2 000 000** |
| First / last timestamp | `0.027441` / `5749.896405` seconds |
| Elapsed span | `5749.868964` seconds, approximately **95.8 minutes** |
| Insert / Cancel | **1 067 532 / 932 468** |
| Buy / sell Insert | **533 840 / 533 692** |
| LIMIT (`G`) / IOC (`F`) Insert | **1 033 029 / 34 503** |
| Minimum/maximum Insert price | **9963 / 10026 ticks**; not the range of executed trade prices |
| Minimum/maximum Insert quantity | **1 / 21 367 lots**; not available book depth or a recommended order size |
| Decreasing / adjacent equal timestamps | **0 / 0** in this file |

The first three actual rows of the previous sample file:

```csv
Time,Operation,OrderId,Side,Volume,Price,Lifespan
0.027441,Insert,1000001,A,26,10001,G
0.030469,Insert,1000002,B,29,9998,G
0.031217,Insert,1000003,B,25,9999,G
```

**Provenance remains unresolved:** the name `sample`, numeric statistics, and commit message cannot establish whether the data is synthetic, recorded market data, or a particular competition round. README and PDF describe an older synthetic trending hour with 53 758 events. That description must not be transferred to the current file without further evidence. Confirm its origin and any equivalence with the public download with the team/organizers.

For each later round, save a manifest: origin, round, download time, filename, SHA-256 of both `.gz` and decompressed CSV, event count, time range, units, and known transformations. Downloaded data belongs in `data/`, not in the submitted strategy.

## 5. How the simulator works

### 5.1 Order book and matching

The engine starts with an empty book, zero cash, and zero inventory. Each Insert first attempts to trade as a taker; a LIMIT residual joins the back of its price queue, while an IOC residual is discarded. Buys match asks at `<= limit`; sells match bids at `>= limit`. Best price has priority, with FIFO at the same price. Each match executes at the **resting maker order's price** (PDF pp. 19–28).

A market taker can match both market and user orders. Our taker skips our own opposite-side orders: **self-trading does not occur**. Our resting orders are nevertheless visible in the public snapshot and can affect its best bid/ask. A signal intended to measure exogenous liquidity should deliberately handle `owner == 'market'`; the public depth cutoff may already have hidden some market orders.

The prescribed future tape does not change in response to our actions, but the shared book, subsequent fills, and trades can change because we consumed or supplied liquidity. What is absent is **a response by future input participants**, not every effect of our orders. Large sizes can produce unrealistic replay results.

### 5.2 Exact ordering and timing

For each market row at time `T`:

1. The engine selects pending send/cancel/modify actions with `ready_at_us <= T`, sorts them by ready time, and executes them. Equal ready times preserve insertion order within the processed batch.
2. For each pending action, time advances to `max(current_ts_us, ready_at_us)`. Penalties and one-second PnL samples accrue during the advance. Execution uses the book state preceding the next market row.
3. Time advances to `T`, and the market Insert/Cancel is processed; matching produces trades and immediate private notifications.
4. `on_order_book_change(snapshot, trades)` is called at `T`, with trades since the previous public callback.

**PDF/README clarification:** although actions are computed while processing the first row after they become due, private events normally carry the **ready time**, not the later row's timestamp. Probe: send at `0 ms`, next row at `6 ms` → ACCEPTED/fill at **5 ms**, public callback at **6 ms**. Between market events, the book has no further external changes. A user-order activation alone does not trigger a public callback.

`on_private_order_update` runs synchronously during matching. Our position state is updated before the next public snapshot. Multiple trades can occur between public callbacks. The API provides no independent timer; regular public decisions cannot be scheduled in the absence of market events.

Actions created by a private callback enter the pending queue for a later activation pass; do not rely on recursive execution within the batch currently being processed.

### 5.3 End of tape and terminal valuation

After the last market row, the engine performs **one more activation pass over all actions pending at that point**, including those due after the tape ends. Additional fills/private callbacks can occur, and internal time can exceed the final row's timestamp. No new public callback follows; chains of actions created by private callbacks at EOF are not guaranteed to complete.

Final inventory is **hypothetically valued**; the engine does not automatically close it with an actual order. Resting orders are not automatically filled by this valuation. `pnl.csv` places final PnL, including this pending-action completion, at the last market row's timestamp so runs on the same tape have matching time coordinates. The final point can therefore include outcomes from actions with later internal timestamps. Evaluate terminal fills and inventory as well as the chart endpoint.

## 6. Strategy API and observability

One `.py` file, one `BaseStrategy` subclass, and a constructor requiring no arguments. Call `super().__init__()` if defining a custom `__init__`. Public interface:

```python
from simulator.models import (
    OrderBookSnapshot, OrderRequest, OrderStatus, OrderType,
    PrivateOrderEvent, Side, Trade,
)
from simulator.strategy import BaseStrategy

class MyStrategy(BaseStrategy):
    def on_order_book_change(self, snapshot: OrderBookSnapshot, trades: list[Trade]) -> None:
        pass

    def on_private_order_update(self, event: PrivateOrderEvent) -> None:
        pass
```

| API / type | Exact meaning |
| --- | --- |
| `snapshot.timestamp_us` | Simulation time of the public snapshot |
| `snapshot.bids`, `snapshot.asks` | **Individual** resting orders, best price first and FIFO within a price; not an aggregated L2 table |
| `BookOrderView` | `order_id`, `side`, `price`, `quantity` = remaining quantity, `owner` = `market`/`user`; frozen dataclass |
| Snapshot depth | Prices at a distance **less than 20** from that side's best price; best bid 10000 → visible bid prices 10000 through 9981, excluding 9980 |
| `Trade` | `timestamp_us`, `price`, `quantity`, `taker_order_id`, `maker_order_id`, `taker_owner`, `maker_owner`, `book_side` |
| `Trade.book_side` | Passive maker's side: `ask` = aggressive buy, `bid` = aggressive sell; not the taker's side |
| `self.send_order(request)` | Returns an ID such as `u000000001` immediately; acceptance/fill occurs after latency |
| `OrderRequest(...)` | Keyword arguments: `side=Side.BUY`, `price=...`, `quantity=...`, `order_type=OrderType.LIMIT` or `IOC`; optional `client_order_id=None` |
| `self.cancel_order(order_id)` | Cancels our resting order after 5 ms |
| `self.modify_order(order_id, new_quantity)` | At activation, requires `0 < new_quantity < current remaining`; preserves FIFO and does not change price |
| `self.now_us()` | Internal time; inside a private callback it may differ from the last public snapshot's time |
| `PrivateOrderEvent` | `timestamp_us`, `order_id`, `status`, `filled_quantity`, `remaining_quantity`, `fill_price`, `message` |

One or both snapshot sides may be empty. L2 features require summing quantities at the same price. The feed contains no stable participant identities, latent fair value, future rows, or complete book beyond the depth cutoff. An order disappearing from the visible window need not indicate cancellation/fill; it may simply have moved outside the 20-tick range.

Private states:

- `ACCEPTED`: validation passed before matching; **does not mean a fill** or imply that the full quantity will rest.
- `PARTIALLY_FILLED` / `FILLED`: one notification per match. `filled_quantity` is the quantity of **this match**, not cumulative order volume. Update inventory/cash from these events and the side of the corresponding user order.
- `CANCELED`: our cancellation or an unfilled IOC residual; `remaining_quantity` reports the canceled residual, not capacity that remains live.
- `MODIFIED`: confirmed size reduction; release capacity according to the confirmation.
- `REJECTED`: a rejected new order, cancellation of an already filled order, or invalid modification. A rejected cancel/modify does not itself cancel an existing order.
- Modifying an unknown/other owner's order produces no private rejection, only a possible `modify_failed` log. Canceling such an ID produces `REJECTED` with a message.

Maintain a map from ID to side, submitted/accepted/remaining quantity, pending cancel/modify, and terminal state. Do not count the same fill twice through private and public feeds. Decide explicitly whether flow features include our own trades; an independent signal can use market–market trades only, with the choice tested through ablation.

## 7. Risk, accounting, and metric definitions

At acceptance, a user order is checked against:

```text
abs(I + s * (R + q)) > 1000  => REJECTED
I = signed inventory
s = +1 for buy, -1 for sell
R = our resting quantity on the same side
q = new order quantity
```

`R` does not include every pending action waiting out latency. An action is checked at activation against current inventory and the resting book. The strategy should conservatively reserve capacity for other in-flight orders and assess buy/sell risk separately. The hard limit of 1000 is not a safe target: penalties start above an absolute position of 100.

```text
buy fill q @ p:   inventory += q; cash -= q*p
sell fill q @ p:  inventory -= q; cash += q*p
penalty = 10000 * integral 1[abs(inventory(t)) > 100] dt_in_seconds
PnL = cash + markout(inventory) - penalty
```

Long inventory is marked out against market bids from best price downward; short inventory against market asks upward, including prices **beyond the public 20-tick window**. Our own orders are ignored. Quantity beyond available depth is valued at the last swept price; if the opposite side is empty, the last trade price is used. `PnL = cash + I * mid` does not hold generally.

Example from PDF p. 36: buying 30 lots at 10001 gives cash −300030; liquidation against bids `12@10000 + 10@9999 + 8@9998` yields 299974; PnL before penalties is **−56**. Entry/exit incurs spread and depth costs even without fees.

| Field in `result.json` | Actual meaning |
| --- | --- |
| `fills` | Number of **distinct user order IDs with at least one fill**; not the number of matches or round trips |
| `traded_volume` | Total matched quantity involving our orders; buys and sells count separately |
| `inventory`, `cash` | Final signed position and cash ledger |
| `mark_price` | With nonzero inventory, average markout price (`markout / I`); when flat, last trade price or 0, not necessarily mid |
| `breach_penalty`, `pnl` | Accumulated penalty and net PnL after subtracting it |
| `pnl_se` | `statistics.stdev(one-second PnL increments) * sqrt(n)`; `None` with fewer than two increments; not a robust correction for autocorrelation/multiple testing |
| `abs_inventory_q50/q68/q95/q997` | Time-weighted absolute inventory quantiles, not quantiles over callback counts |

Probe: a buy order filled in two matches and a sell order filled in one match produce `fills=2`, not 3. `pnl_se` uses internal one-second samples rather than all exported curve points; the final partial interval can be represented differently. It does not by itself establish a p-value or stable profitability.

## 8. CLI, outputs, and diagnostics

| Option | Purpose |
| --- | --- |
| `--strategy`, `--backtest`, `--log-dir` | Required strategy, plain CSV, and output directory paths |
| `--no-logs` | Disables detailed JSONL/CSV logs; retains **metadata.json, result.json, pnl.csv** |
| `--public-depth N` | Defaults to 20 ticks; another value changes the environment and must not be assumed available in competition |
| `--run-log-level info/debug` | Debug adds market/private events and visible public snapshots; substantially larger output |
| `--progress`, `--progress-fd` | Progress reporting; stderr by default, JSON progress rows outside a terminal |

| Output | Contents |
| --- | --- |
| `metadata.json` | Strategy class, data path, latency, limits, penalty rate, trader, and run timestamp |
| `result.json` | Final metrics defined in §7 |
| `pnl.csv` | `elapsed_s,pnl`; one-second samples from the first event plus the final point |
| `events.csv` | `timestamp_us,source,operation,order_id,side,price,quantity`; send/add/cancel/modify and failed actions |
| `trades.csv` | `timestamp_us,price,taker_side,quantity,taker_order_id,maker_order_id,taker_owner,maker_owner` |
| `book_deltas.csv` | `timestamp_us,side,price,owner,qty_diff`; quantity changes for book reconstruction |
| `run.jsonl` | `seq,timestamp_us,kind,payload,level`; scope depends on info/debug |

Side conventions matter: `trades.csv.taker_side=B` corresponds to `Trade.book_side='ask'`, and `A` corresponds to `'bid'`. `book_deltas.csv` is not the original order-level tape. The `events.csv:add` operation is logged when a residual rests in the book, so it alone does not provide a complete ledger of accepted/immediately filled IOC orders. Use private fills/trades and the result.

Detailed logs can occupy hundreds of MB or more. Use `--no-logs` for parameter sweeps; select specific full-log runs for diagnosis. The explorer requires `events.csv`, `trades.csv`, and `book_deltas.csv`. It defaults to `http://127.0.0.1:8050`; change the port with `--port`.

In the explorer, inspect fills against bid/ask, post-fill prices, PnL drops, inventory, and `Add Failed`/`Cancel Failed`. Multiple steps can share a timestamp; a chart alone does not establish the exact decision/fill ordering.

## 9. Competition rules, sandbox, and submission

### History and team

- Use a private repository created from the template, not a public fork (PDF p. 4). Starter: `https://github.com/QminersOrg/qminers-algo-arena`.
- Invite the team and organizer GitHub account **`antoninkriz` with Read access**, ideally before round 1. Repository settings and the invitation have not been verified here.
- During active work, commit at least every **30 minutes**, including failed experiments with a short attempt → outcome note. Preserve Git identity and use Conventional Commits.
- **Never squash, rebase, or force-push research history.** Preserve useful mechanisms behind parameters/flags even after a poor round.
- Teams work independently; do not share code, strategies, or results across teams or request outside help on forums/chats. Ask organizers on Discord. **AI assistance is allowed.** Research must respect team independence and the prohibition on bypassing the sandbox.

### Runtime and allowed code

- One `.py` file **≤1 MiB**, one `BaseStrategy` subclass, and no additional constructor arguments.
- **1 CPU, 2 GB RAM, 15-minute limit, no network**, according to the supplied Dashboard Info. Millions of callbacks require bounded buffers rather than unbounded history.
- Restricted Python 3.13 standard library; numpy/pandas/scipy/scikit-learn at the versions in §3. Simulator imports are limited to public `simulator.models` and `from simulator.strategy import BaseStrategy`.
- Static checks reject, among other things, `os`, `sys`, `io`, `pathlib`, `socket`, `subprocess`, `threading`, `importlib`, `inspect`, `gc`, system/file/introspection mechanisms, `open`, `eval`, `exec`, `getattr`, `type`, dunder attributes, and `str.format`. PDF p. 37 explicitly permits `__init__`; examples do not constitute a complete allowlist.
- Restrictions apply to submitted code. Local research scripts can process permitted public data; the final strategy must not read it from files or access future tape. A notebook, external checkpoint, or additional `.py` files are not automatically submitted with the strategy.
- The local loader imports the module and selects the alphabetically first subclass. **A successful local backtest does not demonstrate server sandbox acceptance.** No complete local sandbox checker has been established here.

### Submission and scoring

- **10 submissions per round**, one evaluation at a time. Public evaluation uses public data; competition scoring uses private data after the deadline.
- **Live Round 2 discrepancy, 2026-11-07 22:42 UTC:** authenticated `GET /api/rounds/current` reports `maxPublicSubmissions: 15`, `publicSubmissionCount: 3`, submissions open until `2026-11-07T23:15:00Z`, and no evaluation in progress. This supersedes the supplied 10-submission limit for this active round only; preserve the original organizer statement above. [Credential-free API evidence](experiments/r2-20261107-222600z-leaderboard-top100/submissions/before.json). The user authorized sequential evaluations of full-tape ranks 1, 2 and 6; exact source hashes and receipts live beside that evidence.
- According to the supplied Dashboard Info, the default final is the latest successful submission; a different one can be selected. A failed submission does not replace a successful final. Check the selection in the dashboard.
- Four progressively harder rounds. Private leaderboards are released after each round, except round 4, which is released at the announcement/on Discord.
- Supplied overall scoring: **`0.8*z1 + 1.0*z2 + 1.0*z3 + 1.2*z4`**, where `zr` standardizes a round's private PnL across teams. Teams with PnL ≤0 or no final are excluded from mean/deviation estimation and scored as having PnL 0; this **does not imply `z=0`**. The available text does not specify zero-deviation behavior, the standard deviation convention, or tie-break rules.

```bash
# This command actually submits a strategy and queues an evaluation.
python3 submit_strategy.py strategies/my_strategy.py
```

The CLI requests a bearer token through a hidden prompt or uses `QMINERS_TOKEN`: request upload URL → upload exact bytes → queue evaluation. Never commit tokens or include them in a research prompt. The CLI does not independently select the final; this does not contradict the server default. After a timeout, inspect the dashboard before retrying to avoid duplicate evaluations. The CLI does not validate the full sandbox or the 1 MiB limit. **No submission was made while preparing this document.**

## 10. Research workflow for this environment

The following are **proposed experiments**, not organizer rules or demonstrated edges. General theory and broader literature belong in my-quant; this section covers specific implications of the Arena contract.

### 10.1 What can be measured

For a new public file, inspect schema, hash, ordering, duplicate IDs/timestamps, unknown cancels, empty sides, and spread/depth after replay. Measure event rate, quantities, IOC share, volatility changes, and regimes. **Insert counts/prices alone cannot establish fill rates, spreads, or trade returns without matching.**

Snapshots support causal best bid/ask, midpoint, spread, quantity at the best/visible prices, queue imbalance, best-price changes, trade flow, and event intensity. For example, `QI=(Qbid-Qask)/(Qbid+Qask)` when the denominator is nonzero; a candidate weighted midpoint is `(ask*Qbid + bid*Qask)/(Qbid+Qask)`. It is not a guaranteed fair value.

For OFI, define the update rule for changes in both best price and quantity. Book OFI, signed trade volume, and snapshot imbalance are different features. Raw tape is order-level, while the callback delivers a depth-limited snapshot; do not claim complete external cancellation or hidden-queue information from callbacks. An order ID is not a participant ID.

### 10.2 Candidates and deep research questions

| Candidate | What to verify in this Arena | How to identify its contribution |
| --- | --- | --- |
| No-trade | Zero ledger/risk and runtime | Accounting check and minimum baseline |
| Small passive maker | FIFO fill probability, waiting time, and negative markouts | Same maker without/with signal under the same inventory budget |
| Inventory-skew maker | Whether adjusting quotes/sizes reduces risk and markout costs | With/without skew; penalty, drawdown, terminal inventory |
| Imbalance / OFI overlay | Prediction of executable future prices after 5 ms rather than explanation of the current move | Separate QI, book OFI, and trade-flow ablations |
| Momentum / mean reversion | Edge sign by horizon, volatility, and regime | Simple causal signal and out-of-time results |
| Cost-gated IOC | Whether movement pays for spread, depth, and price changes during latency | Same signal with IOC, passive execution, and no trading |
| Simple learned model | Leakage-free features/labels, stability, single-file inference, and runtime | Compare against a simple linear/rule-based baseline, not just in-sample fit |

Do not automatically transfer pairs/baskets/options/conversion strategies: the current environment has one instrument and no such API. Optimize execution-aware net PnL and inventory rather than prediction accuracy or trade counts alone.

### 10.3 Validation without future leakage

1. Declare chronological train/validation/final segments or a walk-forward plan before tuning. Randomly shuffling events is unsuitable for this stateful stream.
2. **Do not truncate CSV at the validation start without reconstructing the book.** Orders inserted before the boundary may remain live. Replay the prefix to build the book, enabling trading under a predefined protocol; separately define signal warmup and position resets.
3. The simulator CLI has no `--start/--end` flags, but `ExchangeSimulator.run(start_us=..., end_us=...)` and the central evaluator implement bounded scoring with market-only prefix reconstruction. This is verified by `tests/test_replay_windows.py` and `tests/test_evaluation.py`. Do not present prefix+validation trading as the score of a clean validation window.
4. Features at time `t` use only snapshots/trades and user state available then. Forward labels must not cross split boundaries; use an appropriate time gap for overlapping horizons. Fit scalers/parameters on training data only.
5. Preserve event order and intervals. Define horizons in time: 100 events span different durations across regimes. Account for 5 ms execution latency and empty opposite sides.
6. Compare identical windows, limits, depth, latency, and terminal protocols. Test size, turnover, and more conservative assumptions; label configuration changes as stress tests.
7. Record every trial and the number of variants; freeze parameters before the final test. Do not retrospectively label an inspected/tuned segment unseen. The private leaderboard is not an additional free validation loop.

For each result, save the strategy commit/hash, data hash, configuration, split/warmup/end rules, parameters, runtime, outputs, and conclusion including failures. CLI metadata **does not automatically include code/data hashes or research splits**; add them to the manifest.

### 10.3.1 Shared training-method selection and observed HB5 evidence

The authoritative local workflow is [training protocols](experiments/TRAINING.cs.md), implemented in `experiment_tools/evaluation.py` (`EvaluationSpec`, `make_plan`, `run_evaluation`) and `experiment_tools/time_splits.py` (`make_folds`, `Fold.training_mask`). This is repository functionality, not an organizer requirement. `experiment.py run --config ...` preserves the existing default `expanding-walk-forward-v1`; optional `--training-method rolling` and `--training-method purged-kfold` select distinct versioned protocols. `--plan-only` prints timestamps without tape access, fit, backtest or run allocation. All central methods use only the existing registered train segment; original validation/test/final-opening rules remain unchanged.

| Method | Training information | Interpretation |
| --- | --- | --- |
| Expanding (default) | Growing historical prefix before each validation window | Forward-only deployment estimate with increasing history |
| Rolling | Fixed historical duration before the same validation windows; optional `--training-window-us` | Forward-only estimate emphasizing recent observations |
| Purged K-fold | Other contiguous train-segment blocks, with `--embargo-us` gaps and actual information-interval containment | Supplementary diagnostic; may fit on the future of its validation window |

Training-method choice is independent of the fit recipe: existing verified HB25 feature code uses train-only OLS; fixed policies have no fit. New learned feature contracts need an explicitly implemented and tested fit adapter; selecting a method alone does not train arbitrary models or remove future data from existing weights. Every feature/label interval must fit entirely in one permitted training component. Derive lookbacks/horizons from the actual strategy and add an execution embargo where needed; the optional default gap of zero does not assert the absence of dependencies. Reset strategy/account/orders/online state per fold; reconstruct market state from the tape prefix. Central comparison and dashboard separate protocols and reject incompatible plans; sums of reset-fold PnL do not represent continuous operation.

**Measured evidence, preserved rather than rerun:** [HB5 CV report](experiments/r1-20261107-165500z-hb5-cross-validation/COMPARISON.md), batch `20261107T165947217769Z`, contains 15 completed native runs under the user-authorized development [0,9600) protocol: five 1920 s purged folds, five 1200 s expanding folds and five 1200 s rolling folds. Mean PnL/s: 57.776993 / 58.657737 / 57.768000 respectively; expanding beat rolling in four matched windows, one identical first-window tie. This does not establish a universally superior training method. All folds were positive; maximum observed development inventory was 200 lots, exceeding the ±100 penalty-free band, with penalties deducted. Purged coverage differs from forward coverage, and prior feature/policy selection on this tape limits OOS claims.

The preselected expanding configuration, refitted on eligible development observations, produced 135233.00 PnL on the reserved final replay. The subsequent explicitly requested [continuous full-tape replay](experiments/r1-20261107-165500z-hb5-cross-validation/FULL_REPLAY.md), run `full-20261107T180044622967Z`, processed all 4411336 events without split resets: PnL 694498.73, penalty 1019.27, one-second sampled drawdown 638. Both records include prior exposed data; full replay includes the fit interval. Neither is an untouched holdout, official private competition score, nor directly comparable to the newer default train-only baseline. Preserve original sources/manifests and these separate protocol identities. Sources: linked request/fit/outcome records and source snapshots; observed implementation checks: `tests/test_time_splits.py`, `tests/test_evaluation.py`, `tests/test_replay_windows.py`.

### 10.4 Required research report

Beyond net PnL, include: comparison with no-trade and simple baselines, results by block, maximum drawdown with the PnL curve's sampling frequency, inventory/time outside limits, penalties, fill/cancel/reject diagnostics, spread at decision/fill time, maker/taker volume, waiting time, and post-fill markouts at multiple defined horizons. Additional metrics require calculation; they are not all in `result.json`.

Separate lifecycle/risk bugs from weak signals, and adverse selection from crossing costs and terminal markout. Report runtime/RAM and verification of the single-file submission. Use primary literature sources and explain how their execution models differ from this Arena. Public/synthetic results do not demonstrate private scores or real-market profitability.

## 11. Using my-quant without conflating simulators

Start at the [my-quant wiki](https://github.com/olexamatej/my-quant/wiki) or its [versioned pages](https://github.com/olexamatej/my-quant/tree/master/wiki). The local checkout is a read-only research resource and requires no server:

```bash
KB=/home/metju/my-quant  # adjust to the checkout location
PYTHONDONTWRITEBYTECODE=1 python3 "$KB/kb.py" brief
PYTHONDONTWRITEBYTECODE=1 python3 "$KB/kb.py" search "queue imbalance" --scope wiki --limit 5
PYTHONDONTWRITEBYTECODE=1 python3 "$KB/kb.py" read wiki/analyses/model-guide.md --lines 120
PYTHONDONTWRITEBYTECODE=1 python3 "$KB/kb.py" methods
```

Use brief → search/read → methods → experiment in Arena. Relevant pages: [agent interface](https://github.com/olexamatej/my-quant/blob/master/wiki/analyses/agent-interface.md), [data/simulator selection](https://github.com/olexamatej/my-quant/blob/master/wiki/analyses/data-and-simulator-selection.md), [technical adaptation](https://github.com/olexamatej/my-quant/blob/master/wiki/analyses/arena-technical-rules.md). Preserve their dates and caveats.

The my-quant lab and mock data use **a different schema and policy API**. They are not Arena CSV, the Arena engine, or a current leaderboard. Do not import my-quant into a submission; implement candidates against this repository's `BaseStrategy` API. Tests and synthetic results establish only what that lab's own contract measures. Do not write experiments or new exports into the read-only my-quant checkout.

## 12. Discrepancies, known bugs, and limitations

| Topic | Source versus observed behavior | Implication |
| --- | --- | --- |
| Sample | PDF pp. 7/18/31 and README: synthetic hour, 53 758 events. Previous sample gzip: 2M events, ~95.8 minutes | Do not benchmark against old statistics or slide PnL; new data provenance is unresolved |
| Stuck trend follower | PDF p. 49 resets `_order_in_flight` on `CANCELED/REJECTED`; local file only flips the side | Can remain busy after the first unfilled/rejected IOC. Confirmed by probe; this documentation update does not fix the code |
| Slide results | PDF p. 8: 305 fills, PnL 1878 on the old sample | Not a measured result for the current code/data |
| Depth | PDF p. 15 loosely says “20 levels”; p. 32 and code specify 20 ticks | Do not confuse 20 orders/occupied levels with 20 ticks |
| Latency timestamp | PDF p. 29 emphasizes the next market event; code timestamps private events at ready time | Use actual callback timestamps and account for EOF completion |
| Fills | Common “match count” interpretation versus `len(_filled_order_ids)` | Distinguish unique filled orders from match count |
| Research OFI sign discrepancy | `docs/deep-research-report.md`, “State and causal features”, and the initial local plan 05 used ask-up `-A_previous` and ask-down `+A_current`; the indicator definition `e_bid - e_ask` in `docs/gemini-strat.md` §4.1 instead gives ask-up `+A_previous`, unchanged ask `A_previous - A_current`, ask-down `-A_current` | [L1 OFI experiment registration](experiments/r0-20261107-114338z-l1-ofi/README.md) explicitly chooses the latter definition before any measurement. The ignored implementation plan was corrected; original reports are preserved. This is an algebraic discrepancy between research proposals, not a change to organizer rules or simulator matching |
| Direct engine API | Default `SimulationConfig()` versus CLI configuration | A harness without explicit limits/penalties measures different conditions |
| Sandbox | Local loader only imports; server imposes additional restrictions | Backtest success does not confirm a valid submission |
| Older my-quant information | Local Arena entity dated November 2: weights 10/20/30/40 % and unknown technical rules | More recent supplied Dashboard Info specifies 0.8/1/1/1.2 and standardized PnL; code/PDF now describe the mechanics. Older wiki content is not the current specification |
| Final selection | CLI does not itself select final; Dashboard Info defines a server default | Upload can affect the default final; check dashboard state |

Uncertainty in `pnl_se`, the exogenous future tape, and prior data inspection remain limitations even with positive results. The local wiki was not modified by this update.

## 13. Open questions before strong conclusions

- What is the 2M sample's provenance and relationship to round public data? Do rounds share the instrument/regime or only the API?
- Does the deployed server match the local revision, especially timestamps, EOF handling, and sandbox behavior?
- What is the complete allowlist, and what are the exact rules for embedded trained parameters? Do not assume external files/imports are permitted.
- Which standardization convention, tie-break, and zero-deviation behavior apply? Verify Dashboard Info; it conflicts with the older wiki.
- Which validation/warmup/end protocol will the team adopt, and what has already been inspected during model selection? Splitting an analyzed file does not create a new unseen test.
- Are repository privacy and `antoninkriz` Read access actually configured? They are unconfirmed here.

## 14. Prompt to accompany deep research

Use the following block together with the complete document:

> Propose and critically compare a small number of implementable strategies for the Qminers Arena described here. Use the verified data/execution contract, distinguish hypotheses from rules, and support research claims with primary sources. Do not guess missing properties of the data or private server.
>
> Account for one anonymized instrument, an order-level Insert/Cancel tape, a public snapshot after every event with a 20-tick depth cutoff, FIFO, 5 ms send/cancel/modify latency, private fills, an exogenous future tape, markout against the market book, and inventory penalties beyond ±100. Examine entry/exit costs, queue position, adverse selection, and EOF handling. Public data is not a private score.
>
> Deliver: (1) mechanisms and causal features, (2) profitability and failure conditions, (3) a prioritized experiment/ablation matrix, (4) chronological validation with book reconstruction and leakage prevention, (5) risk management and order lifecycle, (6) metrics and decision criteria, (7) a single-file implementation plan for Python 3.13/1 CPU/2 GB/15 minutes and permitted imports, (8) open questions. Do not treat the buggy trend follower or original sample as evidence of an edge. Do not invent results; identify required data/experiments as next steps.

## 15. Schedule from the supplied Dashboard Info

Times are transcribed from the source; **the supplied text did not specify a timezone**. The PDF identifies the event as November 7, 2026, IMPAKT, MFF UK Prague. This schedule is not a machine-verified current deadline.

| Day | Time | Program |
| --- | --- | --- |
| Saturday | 08–09 / 09–09:30 / 09:30–10:30 | Registration / opening / workshop |
| Saturday | 10:30–12 / 12–13 | Playground / lunch |
| Saturday | **13–18** | **Round 1** |
| Saturday | 18–19 | Dinner |
| Saturday → Sunday | **19–00** | **Round 2** |
| Sunday | 00–01 | Coffee break |
| Sunday | **01–06** | **Round 3** |
| Sunday | 06–07 | Breakfast |
| Sunday | **07–12** | **Round 4** |
| Sunday | 12–13 / 13–14 | Lunch / closing announcement |

## 16. Published Round 1 screen — November 7, 2026

Source: [artifact](https://claude.ai/artifact/BsvMM3h2WtDUmcDYNRjUi8), [preserved HTML and review](research/published_round1_20261107/README.md), fetched around 14:45–14:46 UTC. These are **published claims**, not newly reproduced simulator measurements. Source anchors are the status-report slide, `DATA.stats`, `DATA.books`, `PNL.summary`, and `tick()` in the archived HTML.

- Market summary: 12,000 seconds, 4,411,336 events, 375,234 trades, 13,446,993 lots, one-tick spread reported for 93% of time. It includes 2,401 five-second mid samples and three selected book snapshots. Event-count/duration consistency does not establish CSV identity or matching aggregation definitions.
- Public-score snapshot: 34 teams, best-per-team mean 344,195, median 363,894, SD 142,817, leader 650,611. Status slide publication is 15:31; the last embedded score point is 15:27:15 Prague time. The slide says seven lead changes, 22/34 teams above half the leader and top five within about 25%; individual histories are not included to independently verify these claims.
- The mean/SD curve has a changing team cohort. Its band represents cross-team dispersion, not an individual strategy confidence interval. Private backtests decide final ranking; published scores cannot be directly compared with our shorter local replay windows.
- The screen contains static embedded market/score data. Its countdown computes 18:00 on the viewer's current local date/timezone, rather than an explicit Prague deadline; the decorative hero book uses random animation. Neither is a live market signal.

Research implication (hypothesis only): investigate FIFO execution quality and safe inventory turnover on the existing capacity-sized maker. Detailed [implementation opportunities](research/published_round1_20261107/implementation-notes.md) distinguish existing mechanisms, failed variants, disabled-mechanism replays and proposed controlled experiments. No new strategy improvement, fitting, replay, promotion or submission resulted from this source review.
