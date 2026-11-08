"""Local HTTP upload wrapper around evaluate.py, for trusted strategies."""
from __future__ import annotations

import argparse
import ast
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
import threading
import time
import uuid

REPO = Path(__file__).resolve().parents[1]
MAX_UPLOAD = 1024 * 1024


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address, data: Path, output: Path, timeout: float = 900):
        super().__init__(address, Handler)
        self.data = data.resolve()
        self.output = output.resolve()
        self.timeout = timeout
        self.busy = threading.Lock()

    def evaluate(self, source: bytes) -> tuple[int, dict]:
        job = uuid.uuid4().hex
        directory = self.output / job
        directory.mkdir(parents=True)
        strategy = directory / 'strategy.py'
        strategy.write_bytes(source)
        command = [sys.executable, str(REPO / 'evaluate.py'), str(strategy), str(self.data),
                   '--output', str(directory / 'result')]
        started = time.monotonic()
        response = {'job': job, 'output': str(directory), 'status': 'failed'}
        try:
            with (directory / 'stdout.txt').open('w') as stdout, (directory / 'stderr.txt').open('w') as stderr:
                process = subprocess.run(command, cwd=REPO, stdout=stdout, stderr=stderr, timeout=self.timeout)
            if process.returncode:
                raise RuntimeError(f'Strategy exited with code {process.returncode}; see stderr.txt')
            response.update(status='completed', metrics=json.loads((directory / 'result/result.json').read_text()))
        except subprocess.TimeoutExpired:
            response['error'] = f'Evaluation exceeded {self.timeout:g} seconds'
        except (OSError, ValueError, RuntimeError) as error:
            response['error'] = str(error)
        response['runtime_seconds'] = time.monotonic() - started
        (directory / 'response.json').write_text(json.dumps(response, indent=2))
        return (200 if response['status'] == 'completed' else 500), response


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(30)

    def reply(self, code: int, value: dict):
        body = json.dumps(value).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Connection', 'close')
        self.end_headers()
        self.close_connection = True
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_GET(self):
        if self.path == '/health':
            return self.reply(200, {'status': 'ok', 'busy': self.server.busy.locked(),
                                    'data': str(self.server.data), 'mode': 'full-tape-fixed-weights'})
        self.reply(404, {'error': 'Not found'})

    def do_POST(self):
        if self.path != '/evaluate':
            return self.reply(404, {'error': 'Not found'})
        try:
            if self.headers.get('Transfer-Encoding') or len(self.headers.get_all('Content-Length', [])) != 1:
                raise ValueError('Supply one Content-Length; chunked uploads are unsupported')
            size = int(self.headers['Content-Length'])
            if not 0 < size <= MAX_UPLOAD:
                return self.reply(413, {'error': 'Upload must be 1 byte through 1 MiB'})
            source = self.rfile.read(size)
            if len(source) != size:
                raise ValueError('Incomplete upload')
            compile(source, 'strategy.py', 'exec', ast.PyCF_ONLY_AST)
        except (ValueError, SyntaxError, UnicodeError, OSError) as error:
            return self.reply(400, {'error': str(error)})
        if not self.server.busy.acquire(blocking=False):
            return self.reply(409, {'error': 'Evaluation running; retry after it finishes'})
        try:
            code, response = self.server.evaluate(source)
        except OSError as error:
            code, response = 500, {'status': 'failed', 'error': str(error)}
        finally:
            self.server.busy.release()
        self.reply(code, response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True, help='Plain CSV replayed for every upload')
    parser.add_argument('--output', type=Path, default=Path('logs/evaluator'))
    parser.add_argument('--port', type=int, default=8765)
    args = parser.parse_args()
    if not args.data.is_file():
        parser.error(f'File not found: {args.data}')
    server = Server(('127.0.0.1', args.port), args.data, args.output)
    print(f'Evaluator listening on http://127.0.0.1:{server.server_port}; data={server.data}', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
