"""One declared four-policy comparison; never opens validation/test."""
import concurrent.futures
import json
import os
from pathlib import Path
import subprocess
import sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PYTHON='/home/dev/projects/personal/qminers-templated/.venv/bin/python'
def run(name):
    command=[PYTHON,'experiment.py','run','--config','experiments/configs/'+HERE.name+'-'+name+'.json','--fit','fixed','--model-available-us','1350000000','--member','Dominik Huml','--model','gpt-6.1-sol','--effort','high']
    directory=HERE/'batch'/name;directory.mkdir(parents=True,exist_ok=False)
    (directory/'command.json').write_text(json.dumps(command,indent=2)+'\n')
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',UV_CACHE_DIR='/tmp/qminers-hb25-prefix-uv')
    with (directory/'stdout.txt').open('x') as out,(directory/'stderr.txt').open('x') as err:
        result=subprocess.run(command,cwd=ROOT,env=env,stdout=out,stderr=err)
    text=(directory/'stdout.txt').read_text();print(name,result.returncode,text,flush=True)
    return dict(name=name,exit_code=result.returncode,stdout=text,stderr=(directory/'stderr.txt').read_text())
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    results=list(pool.map(run,['baseline','hb-off','hb-agree','sparse']))
(HERE/'batch-results.json').write_text(json.dumps(results,indent=2)+'\n')
assert all(r['exit_code']==0 for r in results),results
