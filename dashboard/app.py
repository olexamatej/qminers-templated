"""Read-only Round 4 dashboard server: the committed React build plus a JSON API over the 1 s market grid.

Round 4 has no recorded runs yet, so `runs` is always empty and the charts show the market only.
Rebuild the grid with `uv run python -m dashboard.build_market` after the recording changes.
"""

import argparse
import json
from bisect import bisect_right
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import analysis, market

STATIC_DIR = Path(__file__).with_name("static")
SPLIT = "public"
SERIES_FIELDS = ("mid", "bid", "ask", "spread", "imbalance", "signed_volume", "volume", "ofi")


class Api:
    def __init__(self, points: list[dict]) -> None:
        self.points = points
        self.times = [p["timestamp_us"] for p in points]
        self.end_us = self.times[-1] if points else 0

    def state(self) -> dict:
        segments = [{"name": SPLIT, "start_us": 0, "end_us": self.end_us, "locked": False}] if self.points else []
        market_state = {"status": "ověřeno" if self.points else "bez dat", "end_us": self.end_us or None,
                        "points": len(self.points), "digest": ""}
        return {
            "datasets": [{"id": "round-4", "name": "round-4", "label": "Round 4", "provenance": "Veřejná nahrávka Round 4, data/round4_public.csv.gz, vzorkovaná po sekundě.",
                          "first_us": 0, "segments": segments, "market": market_state}],
            "errors": [], "definitions": {}, "metrics": [], "eof": "",
        }

    def series(self, split: str, block: int, t0: int | None, t1: int | None) -> dict:
        if split != SPLIT:
            raise ValueError("Unknown split")
        low, high = 0, self.end_us
        if t0 is not None and t1 is not None:
            low, high = max(low, t0), min(high, t1)
            if low >= high:
                raise ValueError("Empty time window")
        points = self.points[bisect_right(self.times, low):bisect_right(self.times, high)]
        return {
            "interval": [low, high], "block": block,
            "market": {"status": "ověřeno", "t": [p["timestamp_us"] / 1e6 for p in points],
                       **{k: [p[k] for p in points] for k in SERIES_FIELDS}},
            "runs": {}, "blocks": analysis.market_blocks(points, low, high, block), "summary": {},
        }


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
            if not url.path.startswith("/api/"):
                return super().do_GET()
            query = {k: v[0] for k, v in parse_qs(url.query).items()}
            integer = lambda name: int(query[name]) if name in query else None  # noqa: E731
            try:
                match url.path.removeprefix("/api/"):
                    case "state":
                        self.reply(200, api.state())
                    case "runs":
                        self.reply(200, {"runs": [], "errors": []})
                    case "series":
                        self.reply(200, api.series(query.get("split", SPLIT), integer("block") or 300,
                                                   integer("t0"), integer("t1")))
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

    handler = partial(make_handler(Api(market.load())), directory=str(STATIC_DIR))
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
