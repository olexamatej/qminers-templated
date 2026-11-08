import concurrent.futures
import json
import os
from pathlib import Path
import subprocess
import time
configs = [f'sw-{hold}s-p{pull}' for hold in (1, 2) for pull in (0, 1)]
print('FIXED GRID:', configs, flush=True)
def run(cfg):
    out = Path(f'sprint/runs/lane1-{cfg}-depthfix')
    out.mkdir(parents=True, exist_ok=False)
    cmd = ['.venv/bin/python', '-I', 'sprint/lane1/replay.py', '--strategy', f'sprint/lane1/{cfg}.py', '--backtest', 'data/round3_train.csv', '--log-dir', str(out), '--no-logs']
    # -I excludes checkout imports; inherited venv installs simulator editable.
    (out / 'strategy.py').write_text(Path(f'sprint/lane1/{cfg}.py').read_text())
    start = time.monotonic()
    with (out / 'stdout.txt').open('w') as f:
        p = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, env={**os.environ, 'PYTHONDONTWRITEBYTECODE':'1'})
    (out / 'attribution.json').write_text(json.dumps({'member':'Dominik Huml','model':'gpt-6.1-sol','effort':'high','command':cmd,'elapsed_s':time.monotonic()-start,'exit_code':p.returncode}, indent=2))
    print(cfg, 'exit', p.returncode, 'seconds', round(time.monotonic()-start, 1), flush=True)
    if p.returncode:
        print((out / 'stdout.txt').read_text()[-3000:], flush=True)
for k in range(0, len(configs), 3):
    print(subprocess.check_output(['uptime'], text=True).strip(), flush=True)
    # Avoid adding a third worker when the shared devbox is already busy.
    jobs = 3 if os.getloadavg()[0] < 9 else 2 if os.getloadavg()[0] < 11 else 1
    print('workers', jobs, flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        list(pool.map(run, configs[k:k+3]))
