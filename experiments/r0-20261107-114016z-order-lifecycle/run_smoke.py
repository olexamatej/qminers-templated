"""Run matched synthetic candidate/no-trade CLI smoke tests, retaining originals."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
tape = '''Time,Operation,OrderId,Side,Volume,Price,Lifespan
0,Insert,bid,B,2,99,G
0,Insert,ask,A,2,101,G
0.006,Insert,clock,B,1,1,F
0.008,Insert,sell,A,3,99,F
0.014,Insert,bid2,B,3,99,G
0.020,Insert,buy,B,3,101,F
0.026,Insert,ask2,A,3,101,G
0.032,Insert,clock2,B,1,1,F
'''
for role, source in [('baseline', ROOT / 'strategies/template_strategy.py'), ('candidate', HERE / 'strategy.py')]:
    run = HERE / 'runs' / ('smoke-' + role + '-01')
    run.mkdir(parents=True, exist_ok=False)
    shutil.copy2(source, run / 'strategy.py')
    (run / 'tape.csv').write_text(tape)
    logs = ROOT / 'logs' / HERE.name / run.name
    command = [sys.executable, '-m', 'simulator.main', '--strategy', str(run / 'strategy.py'),
               '--backtest', str(run / 'tape.csv'), '--log-dir', str(logs), '--public-depth', '20', '--no-logs']
    (run / 'command.txt').write_text('PYTHONPATH=' + str(ROOT) + ' ' + ' '.join(command) + '\n')
    start = datetime.now(timezone.utc).isoformat()
    begin = time.perf_counter()
    with (run / 'stdout.txt').open('w') as stdout, (run / 'stderr.txt').open('w') as stderr:
        process = subprocess.run(command, cwd=ROOT, env=dict(os.environ, PYTHONPATH=str(ROOT)), stdout=stdout, stderr=stderr)
    elapsed = time.perf_counter() - begin
    (run / 'exit-code.txt').write_text(str(process.returncode) + '\n')
    provenance = dict(start_utc=start, elapsed_seconds=elapsed, exit_code=process.returncode, role=role,
                      matched_run='smoke-candidate-01' if role == 'baseline' else 'smoke-baseline-01',
                      code_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                      python=sys.version, parameters='H=90; max active=16; passive=True; IOC=False; quantity=1',
                      settings='CLI: 5ms / depth20 / free100 / acceptance1000 / penalty10000/s',
                      data_origin='Hand-authored synthetic integration tape; 0–32000us; no split, training, tuning or economic inference.',
                      hashes={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in
                              (run / 'strategy.py', run / 'tape.csv', ROOT / 'uv.lock')})
    (run / 'provenance.json').write_text(json.dumps(provenance, indent=2) + '\n')
    if process.returncode == 0:
        for name in ('result.json', 'metadata.json'):
            shutil.copy2(logs / name, run / name)
    print(json.dumps(dict(role=role, exit_code=process.returncode, elapsed_seconds=elapsed)))
    if process.returncode:
        sys.exit(process.returncode)
