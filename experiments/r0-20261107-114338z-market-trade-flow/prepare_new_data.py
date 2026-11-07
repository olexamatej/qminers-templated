"""Prepare an isolated, non-overwriting local workspace for a new tape.
Does not fit, trade, read future outcomes, submit, or change archived evidence.
"""
import argparse
import json
from pathlib import Path
import shutil
import sys
import harness as h

D = Path(__file__).resolve().parent


def prepare(data, output, origin='user-supplied development tape', round_name='unknown'):
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError('Choose a new workspace; archived runs must never be overwritten')
    data = Path(data).resolve()
    plan = h.make_plan(h.manifest(data, origin, round_name))
    plan['windows']['train']['start_us'] = plan['data']['first_us']+5_000_000
    if plan['windows']['train']['start_us'] > plan['windows']['train']['end_us']:
        raise ValueError('Tape is too short for common5s train warmup and40/60/80 split')
    plan['warmup']='Common5s from tape start; complete causal prefix before each activation'
    mode='trade' if 'trade-flow' in D.name else 'ofi'
    output.mkdir(parents=True)
    for name in ('features.py','parent.py','harness.py','observer.py','diagnostics.py','strategy.py'):
        shutil.copyfile(D/name,output/name)
    for name in ('harness.py','observer.py'):
        path=output/name
        path.write_text(path.read_text().replace('ROOT = Path(__file__).resolve().parents[2]',f'ROOT = Path({str(h.ROOT)!r})'))
    source=(D/'research.py').read_text().replace("MODE='trade' if 'trade-flow' in D.name else 'ofi'",f'MODE={mode!r}')
    source=source.replace("if a.action=='fit':\n", "if a.action=='fit':\n        if (D/'fit.json').exists(): raise FileExistsError('Use a new workspace for a new fit')\n")
    source=source.replace("elif a.action=='signals':h.dump", "elif a.action=='signals':h.dump")
    (output/'research.py').write_text(source)
    h.dump(output/'split-plan.json',plan)
    h.dump(output/'source-provenance.json',dict(parent_experiment=D.name,engine_root=str(h.ROOT),
        files={name:h.sha(D/name) for name in ('strategy.py','features.py','parent.py','research.py','harness.py')},
        status='prepared only; no fitting/trading performed; existing strategy uses archived sample thresholds'))
    (output/'run.py').write_text("import sys, os, subprocess, json, time, hashlib, shutil\nfrom pathlib import Path\nfrom datetime import datetime, timezone\nfrom uuid import uuid4\nD=Path(__file__).resolve().parent\nROOT=Path(ENGINE_ROOT)\nrun=D/'invocations'/(datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')+'-'+uuid4().hex[:10])\nrun.mkdir(parents=True)\ncmd=[sys.executable,str(D/'research.py'),*sys.argv[1:]]\n(run/'command.txt').write_text(' '.join(cmd)+'\\n')\nfiles=['research.py','features.py','parent.py','harness.py','split-plan.json','strategy.py']\nfor name in files:shutil.copyfile(D/name,run/name)\n(run/'provenance.json').write_text(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(),engine_root=str(ROOT),python=sys.version,sha256={f:hashlib.sha256((D/f).read_bytes()).hexdigest() for f in files}),indent=2))\nt=time.monotonic()\nwith (run/'stdout.txt').open('w') as out,(run/'stderr.txt').open('w') as err:\n result=subprocess.run(cmd,env=dict(os.environ,PYTHONPATH=str(ROOT)),cwd=ROOT,stdout=out,stderr=err)\n(run/'status.json').write_text(json.dumps(dict(exit_code=result.returncode,elapsed_s=time.monotonic()-t)))\nfor name in ['fit.json','fit-no-trade-result.json','signal-validation.json']:\n if (D/name).exists():shutil.copyfile(D/name,run/name)\nprint(run)\nsys.exit(result.returncode)\n".replace('ENGINE_ROOT',repr(str(h.ROOT))))
    (output/'README.md').write_text('Prepared new-data workspace. No measurement has run. Final80-100% remains reserved.\n'
        'Frozen strategy.py is the archived sample prototype; economic performance on this tape is unknown.\n'
        'Fit exactly once with: '+sys.executable+' '+str(output/'run.py')+' fit\n'
        'Train candidate: '+sys.executable+' '+str(output/'run.py')+' trade --window train --tau 250000 --soft 25\n'
        'Allowed preregistered taus50000,250000,1000000; freeze highest train PnL before validation.\n'
        'Use an isolated prefix and matched alpha-off baseline for each block. Never run final by default.\n'
        'The copied pinned harness can run exact frozen strategy.py; all runs get unique evidence directories.\n')
    return output


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',required=True);p.add_argument('--output',required=True)
    p.add_argument('--origin',default='user-supplied development tape');p.add_argument('--round',default='unknown')
    a=p.parse_args();print(prepare(a.data,a.output,a.origin,a.round))

if __name__=='__main__':main()
