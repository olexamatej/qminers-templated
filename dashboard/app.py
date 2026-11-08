"""Read-only Round 4 dashboard server: the committed React build plus a JSON API over the 1 s market grid.

Completed full-TRAIN results and curves are loaded from results/.
Rebuild the grid with `uv run python -m dashboard.build_market` (and the book with `dashboard.build_book`) after the recording changes.
"""

import argparse
from collections.abc import Sequence
import json
from bisect import bisect_right
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import analysis, market, runs

STATIC_DIR = Path(__file__).with_name("static")
REPORT_DIR = Path(__file__).resolve().parents[1] / 'analysis' / 'r4-baseline'
REPORT_PREFIX = '/analysis/r4-baseline/'
SPLIT = "train"
MAX_BOOK_COUNT = 120
SERIES_FIELDS = ("mid", "bid", "ask", "spread", "imbalance", "signed_volume", "volume", "ofi")


class Api:
    def __init__(self, points: list[dict], results: Path = runs.RESULTS, book: Sequence[dict] = ()) -> None:
        self.points = points
        self.times = [p["timestamp_us"] for p in points]
        self.book = book
        self.book_times = [row["timestamp_us"] for row in book]
        self.results = results
        self.refresh()

    def refresh(self) -> None:
        self.end_us = self.times[-1] if self.times else 0
        self.runs, self.errors = runs.load(self.results)
        for run in self.runs.values():
            self.end_us = max(self.end_us, round(float(run['receipt']['dataset']['last_time_s']) * 1e6))

    def state(self) -> dict:
        segments = [{"name": SPLIT, "start_us": 0, "end_us": self.end_us, "locked": False}] if self.points else []
        market_state = {"status": "ověřeno" if self.points else "bez dat", "end_us": self.end_us or None,
                        "points": len(self.points), "digest": ""}
        return {
            "datasets": [{"id": "round-4", "name": "round-4", "label": "Round 4", "provenance": "Veřejná nahrávka Round 4, data/round4_public.csv.gz, vzorkovaná po sekundě.",
                          "first_us": 0, "segments": segments, "market": market_state}],
            "errors": self.errors, "definitions": {},
            "metrics": ['pnl', 'breach_penalty', 'fills', 'traded_volume', 'inventory', 'cash', 'mark_price', 'pnl_se'],
            "eof": "Celý veřejný R4 dataset je TRAIN. Jeden souvislý účet, původní váhy bez refitu. Konečná pozice je oceněna likvidací proti tržnímu booku.",
        }

    def series(self, split: str, block: int, t0: int | None, t1: int | None, ids: Sequence[str] = ()) -> dict:
        if split != SPLIT:
            raise ValueError("Unknown split")
        low, high = 0, self.end_us
        if t0 is not None and t1 is not None:
            low, high = max(low, t0), min(high, t1)
            if low >= high:
                raise ValueError("Empty time window")
        points = self.points[bisect_right(self.times, low):bisect_right(self.times, high)]
        curves = {}
        for run_id in ids:
            run = self.find(run_id)
            curve = run['curve']
            if curve is None:
                curves[run_id] = {'status': run['row']['curve']}
                continue
            a = max(0, bisect_right(curve['t'], low / 1e6) - 1)
            b = bisect_right(curve['t'], high / 1e6)
            curves[run_id] = {'status': 'ověřeno', 't': curve['t'][a:b], 'pnl': curve['pnl'][a:b]}
            if 'inventory' in curve:
                curves[run_id]['inventory'] = curve['inventory'][a:b]
        return {
            "interval": [low, high], "block": block,
            "market": {"status": "ověřeno", "t": [p["timestamp_us"] / 1e6 for p in points],
                       **{k: [p[k] for p in points] for k in SERIES_FIELDS}},
            "runs": curves, "blocks": analysis.market_blocks(points, low, high, block), "summary": {},
        }

    def book_at(self, t_us: int, count: int) -> dict:
        """`count` consecutive 1 s book snapshots starting with the one in force at `t_us` (state after the last event <= t)."""
        if not self.book:
            raise ValueError("Book recording is missing")
        if not 1 <= count <= MAX_BOOK_COUNT:
            raise ValueError("Bad count")
        start = max(0, bisect_right(self.book_times, t_us) - 1)
        return {"snapshots": [{"t": row["timestamp_us"] / 1e6, "bids": row["bids"], "asks": row["asks"]}
                              for row in self.book[start:start + count]]}

    def find(self, run_id: str) -> dict:
        if run_id not in self.runs:
            raise ValueError('Unknown run')
        return self.runs[run_id]

    def detail(self, run_id: str) -> dict:
        run = self.find(run_id)
        receipt = run['receipt']
        return {**run['row'], 'notes': [], 'hypothesis': {},
                'segment': {'name': SPLIT, 'start_us': 0, 'end_us': self.end_us, 'locked': False},
                'environment': receipt['replay'], 'git': {'commit': receipt['source_commit']},
                'outcome': receipt, 'log_paths': run['paths'], 'log_status': run['row']['curve']}


def make_handler(api: Api):
    class Handler(SimpleHTTPRequestHandler):
        def reply(self, status: int, body: dict) -> None:
            payload = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(payload)

        def do_GET(self) -> None:
            url = urlparse(self.path)
            if url.path.startswith(REPORT_PREFIX):
                original_directory = self.directory
                self.directory = str(REPORT_DIR)
                self.path = '/' + url.path.removeprefix(REPORT_PREFIX)
                try:
                    return super().do_GET()
                finally:
                    self.directory = original_directory
            if not url.path.startswith("/api/"):
                return super().do_GET()
            query = {k: v[0] for k, v in parse_qs(url.query).items()}
            integer = lambda name: int(query[name]) if name in query else None  # noqa: E731
            try:
                api.refresh()
                match url.path.removeprefix("/api/"):
                    case "state":
                        self.reply(200, api.state())
                    case "runs":
                        self.reply(200, {"runs": [r['row'] for r in api.runs.values()], "errors": api.errors})
                    case "series":
                        self.reply(200, api.series(query.get("split", SPLIT), integer("block") or 300,
                                                   integer("t0"), integer("t1"), query.get('runs', '').split(',') if query.get('runs') else []))
                    case "book":
                        self.reply(200, api.book_at(integer("t") or 0, integer("count") or 1))
                    case "run":
                        self.reply(200, api.detail(query.get('id', '')))
                    case "fills":
                        api.find(query.get('run', ''))
                        self.reply(200, {'status': 'Detailní filly nejsou uložené (běh bez logů)', 'fills': []})
                    case "hypotheses":
                        self.reply(200, {'hypotheses': []})
                    case "compare":
                        selected = [api.find(i)['row'] for i in query.get('runs', '').split(',') if i]
                        self.reply(200, {'runs': [{**r, 'comparison': None} for r in selected], 'params': []})
                    case _:
                        self.reply(404, {"error": "not found"})
            except ValueError as error:
                self.reply(400, {"error": str(error)})

    return Handler


def main() -> None:
    parser = argparse.ArgumentParser(description="Serve the Round 4 dashboard.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8051)
    args = parser.parse_args()

    handler = partial(make_handler(Api(market.load(), book=market.load_book())), directory=str(STATIC_DIR))
    server = ThreadingHTTPServer((args.host, args.port), handler)
    print(f"Round 4 dashboard: http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
