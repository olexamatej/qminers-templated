# Decision audit

Run from a checkout containing the native simulator build and Round 3 data.
The script can live in another worktree; simulator imports and the default
`data/round3.csv` resolve against the current working directory.

```bash
cd /home/dev/.t3/worktrees/qminers-templated/r3-sprint
uptime
.venv/bin/python /home/dev/.t3/worktrees/qminers-templated/t3-cc533dff/tools/decision_audit.py \
  --strategy experiments/r3-20261108-005800z-r2regime-transfer/strategy_C006.py \
  --start 0 --end 3600 --out /tmp/decision-audit-c006-train
```

Use `--start 3600 --end 4800` for validation and a separate output directory.
Use `--data path/to/tape.csv` to override the data. Do not run the reserved
`[4800,6000)` test segment. Check shared CPU load first; at most two concurrent
replays. A missing native engine fails immediately; build it in the caller
checkout with `uv run --extra native python build_native.py` when authorized.

Each invocation performs **one replay**, with a warm book at nonzero starts.
It prints role, late, churn, signal, stale-fill, volatility, queue, inventory,
size, IOC execution and 20-tick/2-second jump tables. `audit.json` contains the
unrounded numbers, simulator result and 1-second PnL curve. `replay.npz` retains
all diag fills, send/private-event records, and bid/ask series for inspection.
Order IDs in the raw log are zero-based send indices; event status codes are
accepted=0, partially_filled=1, filled=2, modified=3, canceled=4, rejected=5.
Events for unknown orders (such as invalid cancels) get distinct negative IDs.
Diag columns are timestamp_us, side (+1/-1), price, lots, queue ahead, prediction,
inventory before fill, role, best bid, best ask. Send columns are ID, timestamp_us,
side, limit price, lots, IOC flag; event columns are ID, timestamp_us, status,
filled lots, fill price. Mid-series timestamps and curve timestamps are microseconds.

If a strategy exposes `diag`, the audit enables and uses its ten-column fill
hook. Otherwise it derives per-match fills and pre-fill inventory from private
events and sends. In that case IOC/LIMIT roles are inferred; MOM/unwind roles,
prediction and queue ahead are unavailable, and those diagnostic tables are
omitted. Missing raw diagnostics use NaN in NPZ; unavailable JSON metrics use null.
Empty/no-trade windows are supported.

Calculations preserve the `/tmp/qm-paired` reference scripts' conventions:
lot-weighted markouts; last observed mid at or before each timestamp, clamped
to the available series; identical bucket endpoints; initial inventory from the
first fill; 100 ms jump grid, 2-second move, 10-second suppression, inventory
500 ms before threshold crossing, and PnL window `[crossing-5s,crossing+30s]`.
Jump PnL windows may overlap. Markouts at the replay end are clamped, not dropped.
The PnL curve is the native simulator's curve, including its final-event sample.
The reference `audit2.py` divides LIMIT sends by 60 regardless of window length;
The printed table and JSON `reference_sends_per_minute_60min` preserve that
convention; JSON `sends_per_minute` also gives the actual duration-adjusted rate.
This tool packages diagnostics; it does not alter strategy decisions.
