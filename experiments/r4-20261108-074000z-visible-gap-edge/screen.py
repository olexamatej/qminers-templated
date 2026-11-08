"""Screen only callback-observable gap alarms; depth proxy is not simulator PnL."""
import bisect
import json
from pathlib import Path
import pickle
import sys

import numpy as np


def episodes(gaps, minimum):
    out = []
    last = -10**12
    for event in gaps:
        if event["n20"] >= minimum and event["t"] - last >= 300_000:
            out.append(event)
            last = event["t"]
    return out


def direction(event, method):
    if method == "pred":
        value = event["pred"] + event["fv"]
    elif method == "inventory":
        value = event["inv"]
    else:
        value = 0
        for tm, side, price, qty in event["quotes"]:
            if tm < event["t"] - 20_000 or qty >= 1000:
                continue
            if (side > 0 and price >= event["bid"]) or (side < 0 and price <= event["ask"]):
                value += side
    return int(value > 0) - int(value < 0)


def sweep(levels, quantity, side, limit):
    filled = cost = 0
    for price, size in levels:
        if side * (price - limit) > 0:
            break
        q = min(quantity - filled, size)
        filled += q
        cost += q * price
        if filled == quantity:
            break
    return filled, cost


def main():
    source = Path(sys.argv[1])
    with source.open("rb") as stream:
        data = pickle.load(stream)
    result = json.loads(source.with_suffix(".result.json").read_text())
    expected = json.loads((Path(__file__).resolve().parent / "recorder-result.json").read_text())
    assert result == expected, (result, expected)
    print("Recorder parity: all result.json fields equal B", flush=True)
    books = data["books"]
    book_times = [row[0] for row in books]
    mid = np.asarray(data["mid"])

    def book_at(tm):
        i = bisect.bisect_left(book_times, tm) - 1
        assert i >= 0 and tm - book_times[i] < 200_000
        return books[i]

    def mid_at(tm):
        return mid[max(0, np.searchsorted(mid[:, 0], tm, side="right") - 1), 1]

    report = []
    details = []
    for minimum in (2, 3, 4):
        candidates = episodes(data["gaps"], minimum)
        for method in ("pred", "quote", "inventory"):
            cells = []
            for event in candidates:
                side = direction(event, method)
                if not side or event["ride"] or event["ride_before"]:
                    continue
                tm = event["t"]
                entry = book_at(tm + 5_000)
                exit_book = book_at(tm + 155_000)
                enter_levels = entry[3 if side > 0 else 2]
                exit_levels = exit_book[2 if side > 0 else 3]
                limit = event["ask"] + 2 if side > 0 else event["bid"] - 2
                extra = max(0, 1000 - max(100, side * event["inv"]))
                q, cost = sweep(enter_levels, extra, side, limit)
                # Sweep all visible exit levels. Any unfilled residual stays unpriced,
                # never assigned price zero. This also omits own impact and later penalties.
                qout, cash = sweep(exit_levels, q, -side, -side * 1_000_000)
                pnl = side * (cash - cost) - (1500 if q else 0) if qout == q else None
                move = side * (mid_at(tm + 155_000) - mid_at(tm + 5_000))
                cell = dict(n=minimum, method=method, t=tm / 1e6, side=side,
                            q=q, qout=qout, pnl=pnl, move=move,
                            pred=event["pred"] + event["fv"], inv=event["inv"],
                            n20=event["n20"], spread=event["ask"] - event["bid"])
                cells.append(cell)
            usable = [c for c in cells if c["pnl"] is not None]
            summary = dict(n=minimum, method=method, all_episodes=len(candidates),
                           incremental_episodes=len(cells), complete_exits=len(usable),
                           nonzero_entries=sum(c["q"] > 0 for c in cells),
                           pnl=sum(c["pnl"] for c in usable),
                           missing_exit_lots=sum(c["q"] - c["qout"] for c in cells))
            print(summary)
            report.append(summary)
            details.extend(cells)
            if minimum >= 3:
                print([(c["t"], c["side"], c["q"], round(c["pnl"] or 0), c["move"]) for c in cells])
    Path(sys.argv[2]).write_text(json.dumps(dict(summary=report, episodes=details), indent=2))


if __name__ == "__main__":
    main()
