"""Record an immutable snapshot and real-engine contract suite output."""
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
run = HERE / 'runs' / sys.argv[1]
run.mkdir(parents=True, exist_ok=False)
for name in ('strategy.py', 'test_lifecycle.py'):
    shutil.copy2(HERE / name, run / name)
command = [sys.executable, str(run / 'test_lifecycle.py'), str(run / 'traces.json')]
env = dict(os.environ, PYTHONPATH=str(ROOT))
(run / 'command.txt').write_text('PYTHONPATH=' + str(ROOT) + ' ' + ' '.join(command) + '\n')
start = datetime.now(timezone.utc).isoformat()
begin = time.perf_counter()
with (run / 'stdout.txt').open('w') as stdout, (run / 'stderr.txt').open('w') as stderr:
    process = subprocess.run(command, cwd=ROOT, env=env, stdout=stdout, stderr=stderr)
elapsed = time.perf_counter() - begin
(run / 'exit-code.txt').write_text(str(process.returncode) + '\n')
hashes = {}
for path in [run / 'strategy.py', run / 'test_lifecycle.py', ROOT / 'uv.lock',
             ROOT / 'simulator/simulator.py', ROOT / 'simulator/models.py', ROOT / 'simulator/strategy.py',
             Path('/home/metju/qminers-templated/docs/deep-research-report.md'),
             Path('/home/metju/qminers-templated/docs/gemini-strat.md')]:
    hashes[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
provenance = dict(start_utc=start, elapsed_seconds=elapsed, exit_code=process.returncode,
                  code_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                  python=sys.version, hashes=hashes,
                  data='Synthetic tapes embedded verbatim with SHA-256 in traces.json. No economic data or holdout.',
                  config='5ms / 20 ticks / 100 free / 1000 acceptance / 10000 penalty per second; H=90, except rejection-only H=1100 probe.',
                  baseline='Explicit expected states and engine inventory/cash on the same tape; economic baseline not applicable.',
                  metadata='Direct API suite: traces.json contains the original SimulationResult model dumps and explicit config. No CLI metadata.json is generated.')
(run / 'provenance.json').write_text(json.dumps(provenance, indent=2) + '\n')
print(json.dumps(dict(run=str(run), exit_code=process.returncode, elapsed_seconds=elapsed)))
sys.exit(process.returncode)
