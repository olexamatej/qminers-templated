# Ten public-market backtest charts

`data/backtest_suite/` contains ten 10-minute, event-level tapes and a [chart overview](../data/backtest_suite/charts.svg). The data is from three public Databento sample files, not from the competition. These are **local stress tests**, not estimates of competition performance. Windows from the same instrument and date are related; the suite is not ten independent trading days.

| Tape | Market and UTC start | Behavior in this window |
| --- | --- | --- |
| `es-quiet` | ESZ5, 2025-09-22 02:00 | Quiet overnight, sparse trades |
| `es-selloff` | ESZ5, 2025-09-22 07:00 | Rise followed by selling |
| `es-open` | ESZ5, 2025-09-22 13:30 | Equity open, bursty activity and reversal |
| `es-uptrend` | ESZ5, 2025-09-22 14:00 | Active rising market |
| `brent-quiet` | Brent, 2025-06-09 04:00 | Sparse trades and quiet book |
| `brent-active` | Brent, 2025-06-09 08:00 | Active two-sided movement |
| `brent-selloff` | Brent, 2025-06-09 13:00 | Selling with a late rebound |
| `brent-rebound` | Brent, 2025-06-09 14:00 | Range followed by an upward move |
| `nvda-open` | NVDA, 2025-09-16 13:30 | Opening burst and decline |
| `nvda-selloff` | NVDA, 2025-09-16 15:00 | Active, persistent decline |

The SVG shows the last *source trade* in each observed five-second bucket; it is a visual orientation aid, not an execution price or a synthetic path. Each CSV starts with the source book reconstructed from the beginning of that sample, followed by the window's market events. CSV times are seconds since the window start; source timestamps are receive times truncated to microseconds. Prices use integer ticks: ES 0.25, Brent 0.01, NVDA 0.01. Volumes are source quantities, not rescaled to Round 1 lots. `manifest.json` records the original and generated SHA-256 values and conversion counts.

## Run a strategy

```bash
.venv/bin/exchange-simulator \
  --strategy strategies/inventory_market_maker.py \
  --backtest data/backtest_suite/es-open.csv \
  --log-dir logs/suite-es-open --no-logs
```

Choose any of the ten names above. Omit `--no-logs` for the explorer. The normal simulator settings apply, including 5 ms latency, position limits in lots, and no fees. Price, size and tick values vary by instrument, so raw PnL and a fixed lot limit are not directly comparable across charts. A no-trade run checks replay, not profitability.

For an exploratory run across the whole suite:

```bash
.venv/bin/python tools/compare.py \
  -s strategies/inventory_market_maker.py -d data/backtest_suite/*.csv -j 1
```

Inspect results per tape; the tool's total PnL and overall ranking mix incompatible instrument units. Use the existing experiment runner and research workflow for recorded strategy research.

## Rebuild

Download the **L3 (MBO)** CSV samples from [Databento's sample page](https://databento.com/tick-data): CME Globex, ICE Europe Commodities, and Nasdaq TotalView ITCH. The exact samples used have the source hashes below. The builder rejects a different file rather than silently changing the suite; if Databento replaces a sample, obtain these exact versions or deliberately revise and revalidate the suite.

```bash
.venv/bin/python tools/build_backtest_suite.py \
  --cme /path/to/cme-mbo.csv --ice /path/to/ice-mbo.csv \
  --xnas /path/to/nasdaq-mbo.csv --output data/backtest_suite
```

The output directory must not exist; choose a new path to retain previous results. `data/` is git-ignored, so keep the generated files locally and preserve or reacquire the source files separately.

To independently reconstruct the source books and check the generated tapes with the native simulator, run:

```bash
.venv/bin/python tools/validate_backtest_suite.py \
  --cme /path/to/cme-mbo.csv --ice /path/to/ice-mbo.csv \
  --xnas /path/to/nasdaq-mbo.csv --suite data/backtest_suite
```

| Source | SHA-256 |
| --- | --- |
| CME ESZ5 | `78583fb4f708f763b95f77cae4f84fdb9a9f823e6c46334b5332fb6828f450b4` |
| ICE Brent | `40d66cee40d1243346db053fd44bbf5c11570dd7cd01f5edbecd4164e53cd842` |
| Nasdaq NVDA | `e9edb1c50ea0ad85e20c67551e735caf855598c5650cfbae7bdc1ee34821ccd0` |

## Conversion limits

The feed is market-by-order, but the Arena CSV supports only complete cancels, limit inserts and IOC inserts. Partial source cancellations and modifications therefore become cancel-and-reinsert operations and **lose original queue priority**. Source fills become opposite-side IOCs; their corresponding source cancellations are accounted for once. A fill may consume a different resting order when priority diverges, especially after our strategy participates. Non-tick-aligned additions and fills missing from the reconstructed source book cannot be represented; conversion counts are in the manifest. The public feed can include hidden, implied, auction, or off-exchange trades that the simulator cannot reproduce. The feed's nanosecond timing is reduced to microseconds. Simulator event-by-event callbacks can expose intermediate states within an exchange event.

These limitations make the tapes useful for stressing behavior, **not** exact historical queue or fill reconstruction. Compare best quotes and trade counts to the source when modifying the converter. Do not use these tapes to claim unseen Round 1 validation or change the locked Round 1 split.

In no-trade native replays, both best prices matched an independently reconstructed source book at 582 of 590 ten-second checkpoints; both prices and displayed sizes matched at 384 of 590. This samples the book, not every event, and does not validate fills when a strategy trades. See `data/backtest_suite/validation.json` for per-window results.

## Bitcoin and Ether

Two additional local tapes, `data/crypto_backtest_suite/btcusd.csv` and `ethusd.csv`, replay Bitstamp BTC/USD and ETH/USD spot order and trade events from 2025-06-01 00:01–00:11 UTC. See their [source-trade charts](../data/crypto_backtest_suite/charts.svg). They supplement the original ten; do not add PnL across instruments. Both prices use $0.01 ticks. One BTC lot is 0.000001 BTC; one ETH lot is 0.00001 ETH. The usual 100-lot penalty-free limit therefore represents 0.0001 BTC or 0.001 ETH. Quantities below one lot are rounded down; fees are omitted. These scales were selected for conversion, not calibrated for the strategies.

The public source is [Tardis's Bitstamp raw feeds](https://docs.tardis.dev/historical-data-details/bitstamp): first-of-month historical feeds need no key. Each per-minute NDJSON file contains both `live_orders` and `live_trades` for `btcusd` and `ethusd`. The raw files used locally are in `data/crypto_source_bitstamp_20250601/`, with their SHA-256 hashes in the generated manifest. `00.ndjson` through `10.ndjson` are minute offsets 0 through 10. Fetch them with:

```bash
mkdir -p data/crypto_source_bitstamp_20250601
for minute in $(seq 0 10); do
  curl --fail --silent --show-error --compressed --get 'https://api.tardis.dev/v1/data-feeds/bitstamp' \
    --data-urlencode 'from=2025-06-01' --data-urlencode "offset=$minute" \
    --data-urlencode 'filters=[{"channel":"live_orders","symbols":["btcusd","ethusd"]},{"channel":"live_trades","symbols":["btcusd","ethusd"]}]' \
    -o "data/crypto_source_bitstamp_20250601/$(printf '%02d' "$minute").ndjson"
done
.venv/bin/python -m tools.build_crypto_backtest \
  --source data/crypto_source_bitstamp_20250601 --output data/crypto_backtest_suite
.venv/bin/python -m tools.validate_crypto_backtest --suite data/crypto_backtest_suite
```

The output path must not already exist. The builder applies pre-snapshot order updates that occurred after the snapshot's exchange timestamp, then reconstructs the book up to the window start. It represents observed trades as IOC orders when the indicated maker is known, and avoids replaying delayed aggressor order messages as new liquidity. Remaining source changes cancel and reinsert orders, losing queue priority; delayed aggressors with resting residuals are omitted. These approximations, rounded volume, exchange-feed timing, omitted market-order entries and skipped unknown makers make this a stress test, not a faithful fill or queue simulation.

For these files, 112 of 119 BTC trades and all 42 ETH trades could be represented. In native no-trade replays, both best prices matched source-book checkpoints every ten seconds at 55/59 BTC checkpoints and 59/59 ETH checkpoints; prices **and sizes** matched at 42/59 and 56/59, respectively. These are sampled book checks, not a validation of historical execution. See `validation.json` and `manifest.json` for details. Full book snapshots may expose intermediate initialization states to strategy callbacks.

To include both crypto tapes when comparing a strategy with the original ten:

```bash
.venv/bin/python tools/compare.py -s strategies/inventory_market_maker.py \
  -d data/backtest_suite/*.csv data/crypto_backtest_suite/*.csv -j 1
```

Inspect each result independently; aggregated PnL mixes different tick and lot units.

### Crypto at observed price increments

The separately generated `data/crypto_exchange_scale/` tapes use the observed price grid in the source window: BTC **$1 per tick** and ETH **$0.10 per tick**. Lots are 0.0001 BTC and 0.001 ETH, so a 100-lot inventory is 0.01 BTC or 0.1 ETH. At the sampled starting prices this is roughly $1,000 and $250 respectively. These are chosen testing units, not standardized contract sizes. Because the engine's penalty is expressed in simulator units, changing this scale also changes the monetary value of a penalty.

```bash
.venv/bin/python -m tools.build_crypto_backtest \
  --source data/crypto_source_bitstamp_20250601 --output data/crypto_exchange_scale --exchange-scale
.venv/bin/python -m tools.validate_crypto_backtest --suite data/crypto_exchange_scale
```

Output must not already exist. Prices must lie exactly on the selected tick grid or conversion fails. Size rounds down to whole lots; two of 119 BTC trades round to zero and seven BTC trades have no represented maker. ETH represents 42/42 trades. Best-price checks matched 55/59 BTC and 59/59 ETH checkpoints; prices and sizes matched 42/59 and 56/59. Conversion and queue limitations above still apply. Changing ticks changes what a strategy sees as one tick, its 20-tick visible depth, and its forecast and execution thresholds; this is a different strategy environment, not merely a change in PnL units. Use the `crypto_exchange_scale` tapes in place of the fine-scale crypto tapes when comparing results.
