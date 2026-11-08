"""Bounded, restartable uploader for the frozen HMM contract (stdlib only).

RUNNER_URL is environment-only. Client receipts describe requested settings;
this API does not export original worker requests, source bundles or curves.
An uncertain POST is never retried: the API has no idempotency/recovery key.
"""
import argparse
import ast
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import random
import re
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

ROOT = Path(__file__).resolve().parents[2]
EXPERIMENT = 'r2-20261107-225600z-hmm-regimes'
BASELINE = '03a46317e4158b23f84b2a0737db89d08252359d8e38191bdf4463c9ea6b0b0c'
DATASET = '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
NAMES = ('baseline', 'disabled', 'full', 'a01_one_state', 'a02_iid', 'a03_hard',
         'a04_no_intercept', 'a05_no_gain', 'a06_passive_only', 'a07_takes_only',
         'a08_no_price', 'a09_no_flow_depth', 'a10_two_states')
PROTOCOL = 'expanding-walk-forward-v1'
ACCOUNT_MODE = 'flat-cold-start-market-history-eof-drain-v1'
SETTINGS = dict(public_depth=20, order_accept_delay_ms=5, max_position=100,
                max_potential_position=1000, position_breach_penalty_per_second=10000.)
TERMINAL = {'completed', 'failed', 'upload-uncertain', 'upload-rejected', 'capacity-exhausted'}


def now():
    return datetime.now(timezone.utc).isoformat()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix('.tmp')
    with temporary.open('w') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)
    descriptor = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def read(path):
    return json.loads(path.read_text())


def fold_plan():
    first = 67 + int((3600000000 - 67) * .375)
    bounds = [first + (3600000000 - first) * k // 5 for k in range(6)]
    return [dict(method='expanding', fold=k + 1, training=[[67, bounds[k]]],
                 validation=[bounds[k], bounds[k + 1]]) for k in range(5)]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class HTTP:
    def __init__(self, base):
        parsed = urllib.parse.urlsplit(base)
        if parsed.scheme != 'https' or not parsed.netloc or parsed.query or parsed.fragment:
            raise ValueError('RUNNER_URL must be a private HTTPS base URL')
        self.base = base.rstrip('/')
        self.secrets = [self.base, parsed.netloc, *filter(None, parsed.path.split('/'))]
        self.opener = urllib.request.build_opener(NoRedirect)

    def clean(self, value):
        if isinstance(value, dict):
            return {self.clean(k): self.clean(v) for k, v in value.items() if k != 'poll'}
        if isinstance(value, list):
            return [self.clean(v) for v in value]
        if isinstance(value, str):
            for secret in sorted(self.secrets, key=len, reverse=True):
                value = value.replace(secret, '[REDACTED]')
            return re.sub(r'https?://[^\s"<>]+', '[REDACTED_URL]', value)
        return value

    def __call__(self, route, data=None, headers=None):
        request = urllib.request.Request(self.base + route, data=data, headers=headers or {})
        with self.opener.open(request, timeout=30) as response:
            return self.clean(json.load(response))


def load_sources(directory):
    manifest = read(directory / 'manifest.json')
    entries = manifest.get('variants', [])
    if (manifest.get('schema_version') != 1 or manifest.get('baseline_name') != 'baseline'
            or manifest.get('parent_source_sha256') != BASELINE
            or len(entries) != 13 or {e['name'] for e in entries} != set(NAMES)
            or not re.fullmatch('[a-f0-9]{64}', manifest.get('models_sha256', ''))):
        raise ValueError('Manifest does not match the frozen thirteen-source contract')
    sources = {}
    for entry in entries:
        name = entry['name']
        if entry['file'] != name + '.py':
            raise ValueError('Unexpected source filename')
        source = (directory / entry['file']).read_bytes()
        if sha(source) != entry['sha256'] or (name == 'baseline' and sha(source) != BASELINE):
            raise ValueError('Frozen source hash mismatch: ' + name)
        if not 0 < len(source) <= 1024 * 1024:
            raise ValueError('Source exceeds upload size limit: ' + name)
        ast.parse(source)
        sources[name] = source
    return manifest, sources


@contextmanager
def single_uploader(out):
    out.mkdir(parents=True, exist_ok=True)
    with (out / '.uploader.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError('Another uploader owns this output directory') from None
        yield


class Batch:
    def __init__(self, manifest, sources, out, attribution, http, *, root=ROOT,
                 budget=1200, retries=120, interval=5, clock=time.monotonic,
                 sleep=time.sleep, jitter=random.uniform):
        if (not math.isfinite(budget) or budget <= 0 or retries <= 0
                or not math.isfinite(interval) or interval <= 0):
            raise ValueError('Retry, polling and time budgets must be positive and finite')
        self.manifest, self.sources, self.out = manifest, sources, out
        self.attribution, self.http, self.root = attribution, http, root
        self.budget, self.retries, self.interval = budget, retries, interval
        self.clock, self.sleep, self.jitter = clock, sleep, jitter
        self.journal_path = out / 'remote-jobs.json'
        self.identity = sha(json.dumps(manifest, sort_keys=True).encode())
        self.journal = read(self.journal_path) if self.journal_path.exists() else {
            'schema_version': 1, 'manifest_sha256': self.identity, 'jobs': {}}
        if self.journal['manifest_sha256'] != self.identity:
            raise ValueError('Manifest changed since this batch started')
        self.jobs = self.journal['jobs']
        for name, record in self.jobs.items():
            if name not in sources or sha(sources[name]) != record['source_sha256']:
                raise ValueError('Resume source hash mismatch')
            if record.get('job') and not re.fullmatch('[a-f0-9]{32}', record['job']):
                raise ValueError('Invalid saved job ID')
            if not re.fullmatch(r'hmm-[a-f0-9]{32}', record['run']):
                raise ValueError('Invalid client receipt ID')
        self.head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()

    def persist(self):
        save(self.journal_path, self.journal)

    def directory(self, record):
        return self.root / 'experiments/runs' / record['run']

    def prepare(self, name):
        if name not in self.jobs:
            self.jobs[name] = dict(status='queued', source_sha256=sha(self.sources[name]),
                                   run='hmm-' + uuid.uuid4().hex, created_utc=now(), attempts=0,
                                   attribution=self.attribution)
            self.persist()
        record = self.jobs[name]
        directory = self.directory(record)
        if not (directory / 'request.json').exists():
            segment = dict(name='train', start_us=67, end_us=3600000000)
            receipt = dict(id=record['run'], created_utc=record['created_utc'],
                hypothesis={'id': EXPERIMENT, 'revision': 1},
                candidate=dict(candidate=EXPERIMENT + '-' + name, dataset=DATASET,
                    strategy='strategy.py', source_sha256={'strategy.py': record['source_sha256']}),
                dataset=dict(id=DATASET, segments=[segment]), segment=segment,
                parent=None, final=False, attribution=record['attribution'],
                baseline_identity={'name': 'IFJ jump-k2 + FAIR_K0.7', 'source_sha256': BASELINE},
                evaluation=dict(protocol=PROTOCOL, scope='train-only', folds=fold_plan(),
                    initial_train_fraction=.375, fit='fixed', model_available_us=1350000000,
                    account_mode=ACCOUNT_MODE, warmup_us=0),
                execution_config=SETTINGS, account_mode=ACCOUNT_MODE,
                environment={'remote_environment_not_exported': True},
                evidence_origin='remote-http-client-receipt-v1', local_source_commit=self.head,
                models_sha256=self.manifest['models_sha256'],
                limitation='Requested fixed contract; original remote requests, source bundles, fit receipts and curves are not exported. Full replay unavailable.')
            save(directory / 'request.json', receipt)
            (directory / 'source').mkdir(exist_ok=True)
            (directory / 'source/strategy.py').write_bytes(self.sources[name])
        # On restart, verify the captured bytes as well as current sources.
        captured = directory / 'source/strategy.py'
        if not captured.exists() and record['status'] == 'queued':
            captured.parent.mkdir(exist_ok=True)
            captured.write_bytes(self.sources[name])
        if sha(captured.read_bytes()) != record['source_sha256']:
            raise ValueError('Captured source hash mismatch: ' + name)
        response_path = directory / 'remote-response.json'
        if record['status'] not in TERMINAL and response_path.exists():
            response = read(response_path)
            if response.get('outcome', {}).get('status') in ('completed', 'failed'):
                self.finish(record, response)
        if record['status'] == 'uploading':
            record.update(status='upload-uncertain', reason='Client stopped during POST; reconcile remotely, never automatically resubmit')
            self.local_outcome(record)
        return record

    def local_outcome(self, record):
        save(self.directory(record) / 'outcome.json', dict(status=record['status'],
             error=record.get('reason'), remote_job=record.get('job')))
        self.persist()

    def finish(self, record, response):
        directory = self.directory(record)
        save(directory / 'remote-response.json', response)
        save(directory / 'outcome.json', response['outcome'])
        record.update(status=response['outcome']['status'], finished_utc=now(),
                      remote_run=response.get('run'))
        record.pop('reason', None)
        self.persist()

    def health(self):
        health = self.http('/health')
        if (health.get('protocol') != PROTOCOL or health.get('folds') != 5
                or health.get('initial_train_fraction') != .375 or health.get('dataset') != DATASET):
            raise ValueError('Remote health does not match dataset/protocol/fold contract')
        save(self.out / 'remote-health.json', health)
        return max(0, min(13, int(health['max_parallel_evaluations']) - int(health['active_evaluations'])))

    def upload(self, name, record):
        headers = {'Content-Type': 'text/x-python', 'X-Member': record['attribution']['member'],
                   'X-Model': record['attribution']['model'],
                   'X-Reasoning-Effort': record['attribution']['reasoning_effort'],
                   'X-Hypothesis': EXPERIMENT + ': ' + name + '; frozen HMM contract v1'}
        save(self.directory(record) / 'command.json', dict(transport='HTTPS', method='POST',
             route='/jobs', headers=headers, source_sha256=record['source_sha256'],
             secret_url='intentionally omitted'))
        record.update(status='uploading', attempts=record['attempts'] + 1)
        self.persist()
        try:
            response = self.http('/jobs', self.sources[name], headers)
            job = response['job']
            if not isinstance(job, str) or not re.fullmatch('[a-f0-9]{32}', job):
                raise ValueError('Invalid job ID')
        except urllib.error.HTTPError as error:
            if error.code == 409:
                record.update(status='queued', reason='HTTP 409 capacity rejection')
            elif error.code in (400, 401, 403, 404, 413):
                record.update(status='upload-rejected', reason='Upload rejected HTTP ' + str(error.code))
            else:
                record.update(status='upload-uncertain', reason='Ambiguous upload HTTP ' + str(error.code))
            self.local_outcome(record)
            return False
        except Exception as error:
            record.update(status='upload-uncertain', reason='POST acceptance unknown (' + type(error).__name__ + '); no automatic retry')
            self.local_outcome(record)
            return False
        record.update(status='running', job=job)
        record.pop('reason', None)
        self.persist()
        save(self.directory(record) / 'remote-job.json', {'job': job})
        self.local_outcome(record)
        return True

    def run(self):
        started = self.clock()
        for name in NAMES:
            self.prepare(name)
        while self.clock() - started < self.budget:
            for record in self.jobs.values():
                if self.clock() - started >= self.budget:
                    break
                if record['status'] != 'running':
                    continue
                try:
                    response = self.http('/jobs/' + record['job'])
                    if response.get('outcome', {}).get('status') in ('completed', 'failed'):
                        self.finish(record, response)
                    else:
                        save(self.directory(record) / 'remote-response.json', response)
                except Exception as error:
                    record['reason'] = 'Polling unavailable (' + type(error).__name__ + '); saved job remains resumable'
                    self.persist()
            queued = [(n, r) for n, r in self.jobs.items() if r['status'] == 'queued']
            for _, record in queued:
                if record['attempts'] >= self.retries:
                    record.update(status='capacity-exhausted', reason='Finite upload retry budget exhausted')
                    self.local_outcome(record)
            queued = [(n, r) for n, r in queued if r['status'] == 'queued']
            if queued:
                try:
                    available = min(self.health(), 13 - sum(r['status'] == 'running' for r in self.jobs.values()))
                except ValueError:
                    for _, record in queued:
                        record['reason'] = 'Remote health contract mismatch; uploads stopped'
                        self.local_outcome(record)
                    raise
                except Exception as error:
                    available = 0
                    self.journal['last_health_error'] = 'Health unavailable (' + type(error).__name__ + ')'
                    self.persist()
                for name, record in queued[:available]:
                    if self.clock() - started >= self.budget:
                        break
                    if not self.upload(name, record):
                        break  # Refresh capacity and jitter before the next upload.
            if all(r['status'] in TERMINAL for r in self.jobs.values()):
                break
            remaining = self.budget - (self.clock() - started)
            if remaining > 0:
                self.sleep(min(30, remaining, self.interval * self.jitter(.8, 1.2)))
        for record in self.jobs.values():
            if record['status'] in ('running', 'queued'):
                record['reason'] = 'Client time budget exhausted; rerun identical command to resume'
                self.local_outcome(record)
        return self.journal


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--member', required=True)
    parser.add_argument('--model', required=True)
    parser.add_argument('--effort', required=True)
    parser.add_argument('--budget-seconds', type=float, default=1200)
    parser.add_argument('--max-retries', type=int, default=120)
    args = parser.parse_args()
    try:
        if args.budget_seconds <= 0 or args.max_retries <= 0:
            raise ValueError('Budgets must be positive')
        attribution = dict(member=args.member, model=args.model, reasoning_effort=args.effort)
        if any(not value.strip() or '\n' in value or '\r' in value for value in attribution.values()):
            raise ValueError('Attribution must be nonempty single-line values')
        http = HTTP(os.environ.get('RUNNER_URL', ''))
        manifest, sources = load_sources(args.sources)
        with single_uploader(args.out):
            batch = Batch(manifest, sources, args.out, attribution, http,
                          budget=args.budget_seconds, retries=args.max_retries)
            from summarize import summarize
            try:
                batch.run()
            finally:
                if batch.journal_path.exists():
                    result = summarize(args.out, ROOT)
        return 0 if all(r['status'] == 'completed' for r in result['rows']) else 1
    except Exception as error:
        # Never echo a transport exception, URL, server body or arbitrary file content.
        print('Collector stopped: ' + type(error).__name__ + '; inspect secret-free receipts. No uncertain upload was retried.')
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
