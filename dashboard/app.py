"""Read-only Round 4 dashboard server: the committed React build plus an empty JSON API.

Round 4 has no recorded runs or datasets yet, so the API reports a single dataset with no
segments and no runs. Add real records here (and to the React views) once they exist.
"""

import argparse
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

STATIC_DIR = Path(__file__).with_name("static")

STATE = {
    "datasets": [
        {
            "id": "round-4",
            "name": "round-4",
            "label": "Round 4",
            "provenance": "",
            "first_us": 0,
            "segments": [],
            "market": {"status": "bez dat", "end_us": None, "points": 0, "digest": ""},
        }
    ],
    "errors": [],
    "definitions": {},
    "metrics": [],
    "eof": "",
}

# path under /api -> JSON body; anything else is a 404.
API = {"state": STATE, "runs": {"runs": []}}


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path.startswith("/api/"):
            body = API.get(path.removeprefix("/api/"))
            payload = json.dumps(body if body is not None else {"error": "not found"}).encode()
            self.send_response(200 if body is not None else 404)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(payload)
            return
        super().do_GET()


def main() -> None:
    parser = argparse.ArgumentParser(description="Serve the Round 4 dashboard.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8051)
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), partial(Handler, directory=str(STATIC_DIR)))
    print(f"Round 4 dashboard: http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
