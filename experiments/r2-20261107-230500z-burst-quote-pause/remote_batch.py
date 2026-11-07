# Adapted from ifj-calm-take-profit/remote_batch.py: attribution, hypothesis text and fit label (IFJ runs with fixed literal coefficients).
"""Run frozen uploads via HTTP; save secret-free receipts and unmodified responses.

The public API does not export original worker requests, fit receipts or PnL CSVs.
request.json below is explicitly a client receipt, never an original remote request.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import threading
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
LOCK = threading.Lock()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value, indent=2)+'\n')
    temporary.replace(path)


def now():
    return datetime.now(timezone.utc).isoformat()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url-file', type=Path, required=True)
    parser.add_argument('--names', nargs='*')
    parser.add_argument('--workers', type=int, default=16)
    parser.add_argument('--repeat', action='store_true')
    args = parser.parse_args()
    base = args.url_file.read_text().strip().rstrip('/')
    def request(route, data=None, headers=None):
        req = urllib.request.Request(base+route, data=data, headers=headers or {})
        with urllib.request.urlopen(req, timeout=30) as result:
            return json.load(result)
    health = request('/health')
    assert health['protocol'] == 'expanding-walk-forward-v1' and health['folds'] == 5
    assert health['initial_train_fraction'] == .375
    save(HERE / 'remote-health.json', health)
    manifest = json.loads((HERE / 'manifest.json').read_text())
    if args.names:
        manifest = [m for m in manifest if m['name'] in args.names]
        assert {m['name'] for m in manifest} == set(args.names)
    # Never repeat an upload after an uncertain POST: preserve its failure for investigation.
    journal_path = HERE / ('repeat-jobs.json' if args.repeat else 'remote-jobs.json')
    journal = json.loads(journal_path.read_text()) if journal_path.exists() else {}
    manifest = [m for m in manifest if m['name'] not in journal]
    git_head = subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip()
    plan = json.loads((HERE / 'plan.json').read_text())
    def run(entry):
        name = entry['name']
        source = (ROOT / entry['strategy']).read_bytes()
        assert hashlib.sha256(source).hexdigest() == entry['sha256']
        headers = {'Content-Type':'text/x-python', 'X-Member':'Dominik Huml','X-Model':'gpt-6.1-sol',
                   'X-Reasoning-Effort':'xhigh', 'X-Hypothesis':f'{HERE.name}: {name}; {entry["description"]}'.encode('ascii','replace').decode()}
        for attempt in range(3):
            try:
                response = request('/jobs', data=source, headers=headers)
                job = response['job']
                break
            except urllib.error.HTTPError as error:
                if error.code not in (409, 429):  # gateway errors seen while the runner is saturated
                    raise RuntimeError(f'Upload rejected with HTTP {error.code}') from None
                time.sleep(3)
            except Exception as error:
                with LOCK:
                    journal[name] = {'status':'upload-uncertain','error_type':error.__class__.__name__,'created_utc':now()}
                    save(journal_path,journal)
                raise RuntimeError('Upload state uncertain; not automatically resubmitted') from None
        else:
            raise RuntimeError('Runner capacity unavailable for 20 minutes')
        with LOCK:
            journal[name] = dict(job=job,status='running',created_utc=now(),source_sha256=entry['sha256'])
            save(journal_path,journal)
        print(f'accepted {name} {job}',flush=True)
        started = time.monotonic()
        while True:
            try:
                result = request('/jobs/'+job)
            except Exception:
                if time.monotonic()-started > 120:
                    raise RuntimeError('Polling deadline exceeded; job preserved for recovery') from None
                time.sleep(1)
                continue
            if result.get('outcome',{}).get('status') in ('completed','failed'):
                break
            if time.monotonic()-started > 120:
                raise RuntimeError('Remote evaluation deadline exceeded')
            time.sleep(1)
        run_id = result.get('run', 'remote-'+job)
        directory = ROOT / 'experiments/runs' / run_id
        directory.mkdir(exist_ok=False)
        candidate = json.loads((ROOT / 'experiments/configs' / (entry['candidate']+'.json')).read_text())
        hypothesis = json.loads((ROOT / 'experiments/hypotheses' / HERE.name / 'r1.json').read_text())
        dataset = json.loads((ROOT / 'experiments/datasets' / (candidate['dataset']+'.json')).read_text())
        receipt = dict(id=run_id,created_utc=journal[name]['created_utc'],candidate=candidate,
                       hypothesis=hypothesis,dataset=dataset,segment=dataset['segments'][0],parent=None,final=False,
                       attribution=dict(member='Dominik Huml',model='gpt-6.1-sol',reasoning_effort='xhigh'),
                       evaluation={**plan,'fit':'fixed'},
                       account_mode='flat-cold-start-market-history-eof-drain-v1',
                       environment={'remote_environment_not_exported':True},
                       evidence_origin='remote-http-client-receipt-v1',
                       remote_job=job,local_source_commit=git_head,
                       limitation='Client receipt; not the original remote request. Remote evaluator source, fit receipts and curves are not exported by this API.')
        save(directory/'request.json',receipt)
        save(directory/'remote-response.json',result)
        save(directory/'outcome.json',result['outcome'])
        save(directory/'command.json',{'transport':'HTTPS','method':'POST','route':'/jobs',
             'headers':headers,'source_sha256':entry['sha256'],'secret_url':'intentionally omitted'})
        (directory/'source').mkdir()
        (directory/'source/strategy.py').write_bytes(source)
        with LOCK:
            journal[name].update(status=result['outcome']['status'],run=run_id,finished_utc=now())
            save(journal_path,journal)
        metrics = result['outcome'].get('metrics',{})
        print(f"finished {name} {result['outcome']['status']} pnl={metrics.get('pnl')} runtime={result['outcome'].get('runtime_seconds')}",flush=True)
        return name
    errors = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(run,entry):entry['name'] for entry in manifest}
        for future in as_completed(futures):
            try:
                future.result()
            except Exception as error:
                errors.append((futures[future],str(error)))
                print('ERROR',futures[future],str(error),flush=True)
    if errors:
        raise SystemExit(1)

if __name__ == '__main__':
    main()
