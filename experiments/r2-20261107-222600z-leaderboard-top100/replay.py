"""Replay every frozen upload with the existing native CLI, then retain a top ten."""
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import shlex
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone

REPORT = Path(__file__).resolve().parent
ROOT = REPORT.parents[1]
DATASET = '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
DATA = Path('/home/lufy/hackathons/qminers/qminers-templated/data/snapshots') / (DATASET + '.csv')


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n')


def main():
    from simulator.simulator import ExchangeSimulator
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    assert hashlib.sha256(DATA.read_bytes()).hexdigest() == DATASET
    selected = json.loads((REPORT / 'selected.json').read_text())
    assert len(selected) == 100 and len({r['job'] for r in selected}) == 100
    assert selected == sorted(selected, key=lambda r: (-r['metrics']['pnl'], r['job']))
    for row in selected:
        assert hashlib.sha256((REPORT / 'runs' / row['job'] / 'strategy.py').read_bytes()).hexdigest() == row['source_sha256']
        assert not (REPORT / 'runs' / row['job'] / 'full').exists(), 'Never overwrite a replay'
    env = os.environ.copy()
    env.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', PYTHONPATH=str(ROOT))
    env.pop('QMINERS_PYTHON', None)
    provenance = dict(dataset_sha256=DATASET, dataset=str(DATA), events=2193064,
                      account='continuous-flat-start-eof-drain', fitting='unchanged uploaded weights; no refit',
                      backend=ExchangeSimulator.__module__, python=sys.version,
                      code_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                      native_manifest=(ROOT / 'simulator/_native_manifest.py').read_text(),
                      attribution=dict(member='LufyCZ', model='gpt-6.1-sol', reasoning_effort='high'),
                      settings=dict(public_depth=20, latency_ms=5, max_position=100,
                                    max_potential_position=1000, breach_penalty_per_second=10000),
                      started_utc=datetime.now(timezone.utc).isoformat(), workers=12)
    write(REPORT / 'provenance.json', provenance)

    def run(row):
        source = REPORT / 'runs' / row['job'] / 'strategy.py'
        out = source.parent / 'full'
        out.mkdir()
        cmd = [sys.executable, '-m', 'simulator.main', '--strategy', str(source), '--backtest', str(DATA),
               '--log-dir', str(out), '--public-depth', '20', '--no-logs', '--progress']
        (out / 'command.txt').write_text(shlex.join(cmd) + '\n')
        record = dict(job=row['job'], leaderboard_rank=row['leaderboard_rank'], source_sha256=row['source_sha256'],
                      leaderboard_pnl=row['metrics']['pnl'], hypothesis=row['hypothesis'],
                      started_utc=datetime.now(timezone.utc).isoformat(), status='running')
        write(out / 'outcome.json', record)
        start = time.monotonic()
        try:
            with (out / 'stdout.txt').open('w') as stdout, (out / 'stderr.txt').open('w') as stderr:
                result = subprocess.run(cmd, cwd=ROOT, env=env, stdout=stdout, stderr=stderr, timeout=900)
            record['exit_code'] = result.returncode
            assert result.returncode == 0, f'CLI exit {result.returncode}; see stderr.txt'
            metrics = json.loads((out / 'result.json').read_text())
            assert math.isfinite(metrics['pnl'])
            progress = [json.loads(line) for line in (out / 'stderr.txt').read_text().splitlines() if line.startswith('{"kind": "progress"')]
            assert progress and progress[-1]['done'] == progress[-1]['total'] == 2193064
            record.update(status='completed', metrics=metrics, events=progress[-1]['done'])
        except Exception as error:
            record.update(status='failed', error=str(error))
        record['runtime_seconds'] = time.monotonic() - start
        write(out / 'outcome.json', record)
        return record

    results = []
    with ThreadPoolExecutor(max_workers=12) as pool:
        for future in as_completed([pool.submit(run, row) for row in selected]):
            row = future.result()
            results.append(row)
            write(REPORT / 'results.json', results)
            print(json.dumps(dict(done=len(results), job=row['job'], status=row['status'], pnl=row.get('metrics', {}).get('pnl'), seconds=round(row['runtime_seconds'], 1))), flush=True)
    ranked = sorted([r for r in results if r['status'] == 'completed'], key=lambda r: (-r['metrics']['pnl'], r['leaderboard_rank']))
    assert len(results) == 100
    write(REPORT / 'top10.json', ranked[:10])
    with (REPORT / 'ranking.csv').open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['full_rank', 'leaderboard_rank', 'job', 'hypothesis', 'full_pnl', 'penalty', 'fills', 'traded_volume', 'final_inventory', 'leaderboard_pnl', 'source_sha256'])
        for rank, row in enumerate(ranked, 1):
            m = row['metrics']
            writer.writerow([rank, row['leaderboard_rank'], row['job'], row['hypothesis'], m['pnl'], m['breach_penalty'], m['fills'], m['traded_volume'], m['inventory'], row['leaderboard_pnl'], row['source_sha256']])
    shortlist = REPORT / 'top10'
    shortlist.mkdir()
    for rank, row in enumerate(ranked[:10], 1):
        (shortlist / f"{rank:02d}-{row['job']}.py").write_bytes((REPORT / 'runs' / row['job'] / 'strategy.py').read_bytes())
    print(json.dumps({'completed': len(ranked), 'failed': 100-len(ranked)}), flush=True)


if __name__ == '__main__':
    main()
