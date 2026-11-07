"""One-pass market-only R2 prefix replay and six predefined regime summaries."""

from array import array
import argparse
import json
from pathlib import Path

import numpy as np

from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy


SOURCE = Path("/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/data/round2.csv")
OUTPUT = Path(__file__).resolve().parent
END_US = 3_600_000_000
DATA_SHA256 = "88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4"
WINDOWS = (
    ("prefix", 67, 1_350_000_041),
    ("F1", 1_350_000_041, 1_800_000_032),
    ("F2", 1_800_000_032, 2_250_000_024),
    ("F3", 2_250_000_024, 2_700_000_016),
    ("F4", 2_700_000_016, 3_150_000_008),
    ("F5", 3_150_000_008, 3_600_000_000),
)
PNL = {
    "F1": {"HB5 refit": 18840, "TSL0 refit": 18230, "VOL21 refit": 21907,
           "delta refit": 3677},
    "F2": {"HB5 refit": -32968, "TSL0 refit": -16090, "VOL21 refit": 11496,
           "delta refit": 27586},
    "F3": {"HB5 refit": -8679, "TSL0 refit": 547, "VOL21 refit": 13922,
           "delta refit": 13375},
    "F4": {"HB5 refit": 13766, "TSL0 refit": 11446, "VOL21 refit": 9823,
           "delta refit": -1623},
    "F5": {"HB5 refit": 19036, "TSL0 refit": 17365, "VOL21 refit": 18123,
           "delta refit": 758},
}
CACHE = Path("/tmp/r2_regime_stats_20261107_market.npy")
SUMMARY = OUTPUT / "summary.json"


class Observer(BaseStrategy):
    """Record only market L1, first-level sizes/counts, and aggressive flow."""

    def __init__(self):
        super().__init__()
        self.rows = array("q")

    def on_order_book_change(self, snapshot, trades):
        bid = snapshot.bids[0].price if snapshot.bids else 0
        ask = snapshot.asks[0].price if snapshot.asks else 0
        bid_qty = ask_qty = bid_qty2 = ask_qty2 = bid_count = ask_count = 0
        for order in snapshot.bids:
            if order.price == bid:
                bid_qty += order.quantity
                bid_count += 1
            elif order.price == bid - 1:
                bid_qty2 += order.quantity
            else:
                break
        for order in snapshot.asks:
            if order.price == ask:
                ask_qty += order.quantity
                ask_count += 1
            elif order.price == ask + 1:
                ask_qty2 += order.quantity
            else:
                break
        buy_vol = sum(trade.quantity for trade in trades if trade.book_side == "ask")
        sell_vol = sum(trade.quantity for trade in trades if trade.book_side == "bid")
        if bid and ask and ask > bid:
            self.rows.extend((snapshot.timestamp_us, bid, ask, bid_qty, ask_qty,
                              bid_qty2, ask_qty2, bid_count, ask_count, buy_vol, sell_vol))

    def on_private_order_update(self, event):
        pass


def weighted_median(values, weights):
    order = np.argsort(values, kind="stable")
    cumulative = np.cumsum(weights[order])
    index = np.searchsorted(cumulative, weights.sum() / 2, side="left")
    return float(values[order[index]])


def acf1_one_second(ts, mid, lo, hi):
    """Pearson lag-1 correlation of equal, window-anchored 1 s mid changes."""
    base = max(lo, int(ts[0]))
    endpoints = base + np.arange(1, (hi - base) // 1_000_000 + 1, dtype=np.int64) * 1_000_000
    endpoints = endpoints[endpoints < hi]
    if len(endpoints) < 3:
        return None
    starts = endpoints - 1_000_000
    start_indices = np.searchsorted(ts, starts, side="right") - 1
    end_indices = np.searchsorted(ts, endpoints, side="left") - 1
    if np.any(start_indices < 0) or np.any(end_indices < 0):
        return None
    changes = mid[end_indices] - mid[start_indices]
    if np.std(changes[:-1]) == 0 or np.std(changes[1:]) == 0:
        return None
    return float(np.corrcoef(changes[:-1], changes[1:])[0, 1])


def write_summary(rows, callback_rows, correlation=None):
    result = {
        "source": str(SOURCE),
        "source_sha256_supplied": DATA_SHA256,
        "replay_end_exclusive_us": END_US,
        "observer_callback_rows": callback_rows,
        "pnl_basis": "R2 refit run; values supplied for this task",
        "windows": rows,
        "researcher": "Dominik Huml / gpt-6-luna / xhigh",
        "complete": correlation is not None,
    }
    if correlation is not None:
        result["descriptive_pearson_r_stat1_vs_delta_vol21_refit_F1_F5"] = correlation
    temporary = SUMMARY.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    temporary.replace(SUMMARY)
    return result


def summarize(d, callback_rows):
    ts = d[:, 0]
    mid = (d[:, 1].astype(np.float64) + d[:, 2]) / 2
    spread = d[:, 2] - d[:, 1]
    changes = np.r_[0.0, np.abs(np.diff(mid))]
    cumulative = np.cumsum(changes)
    anchor = np.searchsorted(ts, ts - 10_000_000, side="right") - 1
    trailing = cumulative - cumulative[np.maximum(anchor, 0)]
    next_ts = np.r_[ts[1:], END_US]

    summaries = []
    for label, lo, hi in WINDOWS:
        weights = np.maximum(0, np.minimum(next_ts, hi) - np.maximum(ts, lo)).astype(np.float64)
        duration = float(weights.sum())
        expected_duration = hi - max(lo, int(ts[0]))
        if duration != expected_duration:
            raise ValueError(f"{label}: callback coverage {duration} != expected {expected_duration}")
        if duration <= 0:
            raise ValueError(f"{label}: no valid callback coverage")
        active = weights > 0
        gross_aggressive = ((d[:, 9] + d[:, 10]) * ((ts >= lo) & (ts < hi))).sum()
        first = int(np.flatnonzero(active)[0])
        last = int(np.flatnonzero(active)[-1])
        summaries.append({
            "window": label,
            "start_us": lo,
            "end_exclusive_us": hi,
            "valid_callback_exposure_us": int(duration),
            "vol_gt_21_time_fraction": float(weights[trailing > 21].sum() / duration),
            "trailing_abs_mid_change_10s_weighted_median_ticks": weighted_median(trailing, weights),
            "spread_1_time_fraction": float(weights[spread == 1].sum() / duration),
            "aggressive_lots_per_second": float(gross_aggressive / (duration / 1_000_000)),
            "abs_mid_net_change_ticks": float(abs(mid[last] - mid[first])),
            "mid_range_ticks": float(mid[active].max() - mid[active].min()),
            "mid_change_1s_lag1_autocorrelation": acf1_one_second(ts, mid, lo, hi),
            "pnl": PNL.get(label),
        })
        write_summary(summaries, callback_rows)

    fold_fraction = np.array([row["vol_gt_21_time_fraction"] for row in summaries[1:]])
    fold_delta = np.array([row["pnl"]["delta refit"] for row in summaries[1:]], dtype=np.float64)
    corr = float(np.corrcoef(fold_fraction, fold_delta)[0, 1])
    return write_summary(summaries, callback_rows, corr)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", type=Path,
                        help="reuse a saved market-only cache; do not replay")
    args = parser.parse_args()
    if args.cache:
        d = np.load(args.cache, mmap_mode="r")
    else:
        if ExchangeSimulator.__module__ != "simulator._engine_native":
            raise RuntimeError("Expected the native simulator backend")
        config = SimulationConfig(public_depth=20, max_position=100,
                                  max_potential_position=1000,
                                  position_breach_penalty_per_second=10000.0,
                                  order_accept_delay_ms=5)
        observer = Observer()
        ExchangeSimulator(observer, config).run(SOURCE, start_us=0, end_us=END_US)
        d = np.frombuffer(observer.rows, dtype=np.int64).reshape(-1, 11).copy()
        np.save(CACHE, d)
    callback_rows = int(len(d))
    if callback_rows == 0 or d.shape[1] != 11 or np.any(d[:, 0] >= END_US):
        raise ValueError("Cache/replay has invalid shape, no rows, or a callback at/after end_us")
    if args.cache and int(d[-1, 0]) < WINDOWS[-1][1] - 2_000_000:
        raise ValueError("Cache does not cover the end of F5")
    result = summarize(d, callback_rows)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
