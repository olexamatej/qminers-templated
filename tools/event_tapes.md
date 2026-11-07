# Event tapes for execution stress tests

Build four separate simulator-ready CSV tapes from one source training window:

```bash
uv run python -m tools.generate_event_tapes --input data/round1.csv.gz \
  --start 60 --end 660 --out-dir data/event_stress
```

CSV and CSV.GZ input use the Arena schema
`Time,Operation,OrderId,Side,Volume,Price,Lifespan`. String and numeric source IDs
are supported. Supply the original tape including the prefix, not a sliced file.
The output directory must be new. Failed generation leaves no published output.
Defaults select `[60,660)` seconds and enforce `end <= train-end`, with
`--train-end 7200`. Keep that cutoff for Round 1; reserved suffix events are not
parsed. The manifest hashes the full input file for identity only.

| File | Transformation |
| --- | --- |
| `baseline.csv` | Original event timing and quantities |
| `fast.csv` | Twice the event rate; simulator latency stays 5 ms |
| `thin.csv` | Halve G (LIMIT) quantities, including initial remaining quantities |
| `large-ioc.csv` | Double F (IOC) quantities; initial book unchanged |

Quantities round to the nearest integer, with a minimum of one lot. G includes
marketable LIMITs, so the thin case is not a pure change to passive liquidity.
F does not include every aggressive order. No price noise, mirroring, shuffled
events or artificial trades are added. Trades arise from ordinary FIFO matching.
Time compression rounds to microseconds and retains row order for ties.

The generator reconstructs the source book before `start`, preserving remaining
quantities and FIFO order. It seeds each output with resting orders at time zero;
window events start at 1 microsecond. Each insertion gets a fresh numeric output
ID, avoiding both source reuse and simulator user-ID collisions. Cancels target
the corresponding insertion; even unknown cancels retain their timestamp and
callback. If changed fills leave an old source-ID incarnation alive when that
ID is reused, an explicit cancellation retires it before the new insertion.
The manifest counts those extra cancellations.

## Replay

Exclude bootstrap callbacks by starting the strategy at 1 microsecond, using the
existing comparison tool's replay window:

```bash
uv run python -m tools.compare -s strategies/inventory_market_maker.py \
  -d data/event_stress/*.csv --start 0.000001 -j 1
```

For recorded strategy research, follow the experiment registration/runner
workflow. In direct Python use, call `engine.run(path, start_us=1)` and supply the
competition risk/latency settings. The plain simulator CLI can read these CSVs,
but it will also call the strategy during time-zero book initialization.

Generate another window into another directory. **Run each tape independently**;
concatenation would join unrelated order lifecycles and strategy inventories.
No heartbeat or fake event extends the tape beyond its last source event. Input
must reach the requested exclusive end; otherwise generation fails.

## Evidence and limits

`manifest.json` records the source, generator/helper and output SHA-256 values,
source window, scaling factors, bootstrap size, output times and matching counts.
Generation is deterministic; no random seed is needed. Automated tests compare
the unchanged case's books, FIFO trade sequence and callbacks against the native
simulator on a fixture, and replay all stress cases.

The initial generated set at `data/event_stress/` uses Round 1 training seconds
`[60,660)`: 220,541 source events plus 94 bootstrap orders per tape. Native
no-trade replay fingerprints matched every baseline callback's timestamp, visible
orders (price, quantity and FIFO order) and trades to the original source window.
The fast case retained the same market book/trade sequence with compressed time;
thin and large-ioc changed that sequence. A separate native fixture confirms that
a passive order fills before a 6 ms source sell but misses the same sell compressed
to 3 ms with the simulator's 5 ms acceptance delay. These are integrity checks,
not measurements of a candidate strategy's profitability or robustness.

These tapes deliberately reuse historical prices and order flow. Changed sizes
can change which orders fill, while later source events do not adapt to those
changes or to the strategy. They are execution stress cases, not independent
market draws, realistic counterfactual histories or evidence of an unseen edge.
A state-dependent event model would be a separate generator. The existing
[`data/generate_snapshots.py`](../data/generate_snapshots.py) remains the tool for
labeled ML snapshots; it cannot recover event tapes from aggregated books.
