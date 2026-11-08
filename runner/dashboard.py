"""Read-only node dashboard and HTTP gateway to the uninterrupted evaluator."""
import argparse
import hmac
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import re
from pathlib import Path
import socket
import threading
import time

DATASET = '1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15'

class Dashboard(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address, state, secret, upstream):
        super().__init__(address, Handler)
        self.state, self.secret, self.upstream = state, secret, upstream
        self.previous = {}
        self.sample_lock = threading.Lock()
        self.archive_lock = threading.Lock()
        self.cached = None
        self.updated = 0
        self.jobs = {}

    def telemetry(self):
        if time.monotonic() - self.updated >= 2 and self.archive_lock.acquire(blocking=False):
            threading.Thread(target=self.collect, daemon=True).start()
        return self.cached or {'loading': True, 'jobs_loaded': len(self.jobs)}

    def collect(self):
        try:
            self.cached = self.snapshot()
        except (OSError, ValueError) as error:
            if self.cached is None:
                self.cached = {'loading': True, 'error': str(error)}
        finally:
            self.updated = time.monotonic()
            self.archive_lock.release()

    def snapshot(self):
        cores = []
        with self.sample_lock:
            for line in Path('/proc/stat').read_text().splitlines():
                fields = line.split()
                if not fields[0].startswith('cpu'):
                    continue
                values = list(map(int, fields[1:9]))
                total, idle = sum(values), sum(values[3:5])
                previous = self.previous.get(fields[0])
                usage = None if previous is None or total == previous[0] else round(100 * (1 - (idle - previous[1]) / (total - previous[0])), 1)
                self.previous[fields[0]] = (total, idle)
                cores.append({'cpu': fields[0], 'percent': usage})
        memory = {line.split(':')[0]: int(line.split()[1]) for line in Path('/proc/meminfo').read_text().splitlines()}
        jobs = []
        for path in self.state.glob('*.json'):
            try:
                previous = self.jobs.get(path.stem)
                # Terminal records are immutable; retries always receive a new job ID.
                if previous and previous['status'] != 'running' and 'fit_policy' in previous:
                    if previous.get('dataset') == DATASET:
                        jobs.append(previous)
                    continue
                result = json.loads(path.read_text())
                directory = self.state / path.stem
                dataset = result.get('dataset')
                if dataset != DATASET:
                    continue
                if result.get('outcome', {}).get('status') == 'running' and (directory / 'walk-forward.json').exists():
                    partial = json.loads((directory / 'walk-forward.json').read_text())
                else:
                    partial = result
                meta_path = directory / 'upload.json'
                meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
                outcome = partial.get('outcome', {})
                folds = outcome.get('completed_folds')
                if folds is None:
                    folds = len(list((directory / 'experiments/runs').glob('*/folds/*/outcome.json')))
                full = result.get('full_tape', {})
                status = result.get('status', result.get('outcome', {}).get('status', 'unknown'))
                fit = partial.get('fit')
                available = partial.get('model_available_us', meta.get('model_available_us', 0))
                run = partial.get('run')
                if not fit and isinstance(run, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,101}', run):
                    request = directory / 'experiments/runs' / run / 'request.json'
                    if request.exists():
                        evaluation = json.loads(request.read_text()).get('evaluation', {})
                        fit, available = evaluation.get('fit'), evaluation.get('model_available_us', available)
                available = int(available)
                policy = ('fixed' if available > 0 else 'unknown') if fit == 'fixed' else (
                    'auto' if fit else ('unknown' if status == 'completed' else meta.get('fit', 'auto')))
                row = {'job': path.stem, 'dataset': dataset, 'status': status,
                             'fit': fit, 'fit_policy': policy, 'requested_fit': meta.get('fit', 'auto'),
                             'model_available_us': available,
                             'stage': 'full tape' if status == 'running' and partial is not result else status,
                             'full_tape': full,
                             'created': meta_path.stat().st_mtime if meta_path.exists() else path.stat().st_mtime,
                             'folds': folds, 'member': meta.get('member', ''), 'model': meta.get('model', ''),
                             'hypothesis': meta.get('hypothesis', ''), 'run': partial.get('run'),
                             'runtime_seconds': None if status == 'running' else (outcome.get('runtime_seconds', 0) + full.get('runtime_seconds', 0)),
                             'metrics': outcome.get('metrics', {}),
                             'error': outcome.get('error') or full.get('error'), 'performance': outcome.get('performance')}
                self.jobs[path.stem] = row
                jobs.append(row)
            except (OSError, ValueError):
                continue  # A concurrent upload may still be creating its metadata.
        return {'time': time.time(), 'node': socket.gethostname(), 'cpus': cores,
                'memory_total_kb': memory['MemTotal'], 'memory_available_kb': memory['MemAvailable'],
                'load': os.getloadavg(), 'jobs': sorted(jobs, key=lambda row: (row['status'] != 'running', -row['created']))}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def setup(self):
        super().setup()
        self.connection.settimeout(30)

    def send(self, status, content, mime):
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(content)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Connection', 'close')
        self.end_headers()
        try:
            self.wfile.write(content)
        except (BrokenPipeError, ConnectionResetError):
            pass  # A closed browser does not invalidate the cached telemetry.
        self.close_connection = True

    def do_GET(self):
        parts = self.path.split('/')
        if len(parts) < 2 or not hmac.compare_digest(parts[1], self.server.secret):
            return self.send(404, b'Not found', 'text/plain')
        route = '/'.join(parts[2:])
        if route in ('', 'dashboard'):
            return self.send(200, Path(__file__).with_name('dashboard.html').read_bytes(), 'text/html; charset=utf-8')
        if route == 'status':
            return self.send(200, json.dumps(self.server.telemetry()).encode(), 'application/json')
        self.proxy()

    def do_POST(self):
        self.proxy()

    def proxy(self):
        try:
            lengths = self.headers.get_all('Content-Length', [])
            if self.headers.get('Transfer-Encoding') or len(lengths) > 1:
                return self.send(400, b'Invalid request framing', 'text/plain')
            size = int(lengths[0]) if lengths else 0
            if not 0 <= size <= 1024 * 1024:
                return self.send(413, b'Upload exceeds 1 MiB', 'text/plain')
            body = self.rfile.read(size)
            if len(body) != size:
                return self.send(400, b'Incomplete upload', 'text/plain')
            connection = http.client.HTTPConnection('127.0.0.1', self.server.upstream, timeout=30)
            try:
                connection.request(self.command, self.path, body=body, headers={key: value for key, value in self.headers.items() if key.lower() not in ('host', 'connection')})
                response = connection.getresponse()
                self.send(response.status, response.read(), response.getheader('Content-Type', 'application/json'))
            finally:
                connection.close()
        except (OSError, ValueError, http.client.HTTPException):
            self.send(502, b'Evaluator temporarily unavailable', 'text/plain')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state', type=Path, required=True)
    parser.add_argument('--secret-file', type=Path, required=True)
    parser.add_argument('--port', type=int, default=8767)
    parser.add_argument('--upstream', type=int, default=8766)
    args = parser.parse_args()
    Dashboard(('127.0.0.1', args.port), args.state, args.secret_file.read_text().strip(), args.upstream).serve_forever()
