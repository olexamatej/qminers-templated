"""Immutable technical evidence; economic comparisons require frozen baseline03."""
from datetime import datetime,timezone
import hashlib,json,os,shlex,shutil,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
run=HERE/'runs'/sys.argv[1];run.mkdir(parents=True,exist_ok=False)
for name in ('strategy.py','test_strategy.py','calibrate.py','diagnostics.py'):
    if (HERE/name).exists():shutil.copy2(HERE/name,run/name)
cmd=[sys.executable,str(run/'test_strategy.py')]
(run/'command.txt').write_text('PYTHONPATH='+str(ROOT)+' '+shlex.join(cmd)+'\n')
hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [*run.glob('*.py'),ROOT/'uv.lock',*sorted((ROOT/'simulator').glob('*.py'))]}
provenance=dict(start_utc=datetime.now(timezone.utc).isoformat(),code_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),python=sys.version,hashes=hashes,
    data='Synthetic tape embedded in test_strategy.py; deterministic fake API races; no economic data accessed.',settings='5ms/20ticks/100/1000/10000; H90; source defaults and explicit test overrides',baseline='asserted states and engine ledger, not economic baseline03')
start=time.monotonic()
with (run/'stdout.txt').open('w') as out,(run/'stderr.txt').open('w') as err:
    result=subprocess.run(cmd,cwd=ROOT,env=dict(os.environ,PYTHONPATH=str(ROOT)),stdout=out,stderr=err)
provenance.update(elapsed_seconds=time.monotonic()-start,exit_code=result.returncode)
(run/'exit-code.txt').write_text(str(result.returncode)+'\n')
(run/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
(run/'provenance.md').write_text('Technical contracts. Exact hashes, environment, timing and configuration in provenance.json. No economic inference.\n')
print(json.dumps(dict(run=str(run),exit_code=result.returncode)))
sys.exit(result.returncode)
