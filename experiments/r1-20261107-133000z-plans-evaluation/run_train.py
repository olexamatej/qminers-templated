"""Frozen Round 1 train replay using the existing native CLI harness."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import shutil
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from finalization_tools.learn import h, ROOT
from experiment_tools.runner import environment
from simulator.simulator import ExchangeSimulator

D=Path(__file__).resolve().parent

def run(item):
    name,source=item
    assert ExchangeSimulator.__module__=='simulator._engine_native'
    directory=h.run(D/'export-plan.json','train',ROOT/source,D/'runs')
    h.dump(directory/'backend.json',{'backend':ExchangeSimulator.__module__,'environment':environment(),
        'native_sha256':{p.name:h.sha(p) for p in (ROOT/'simulator').glob('*.so')}})
    status=json.loads((directory/'status.json').read_text())
    record={'method':name,'run':str(directory.relative_to(ROOT)),'source':source,
        'source_sha256':h.sha(ROOT/source),'exit_code':status['exit_code']}
    if status['exit_code']==0:
        record['metrics']=json.loads((directory/'summary.json').read_text())
    h.dump(D/(name+'-run.json'),record)
    # Reconstructible ignored prefixes consume ~200MB each; retain their hashes in provenance.
    logs=Path(json.loads((directory/'provenance.json').read_text())['logs'])
    (logs/'prefix.csv').unlink(missing_ok=True)
    print(name,record.get('metrics',{}).get('pnl'),status['exit_code'],flush=True)
    return record

def main():
    p=argparse.ArgumentParser();p.add_argument('--learned',action='store_true');a=p.parse_args()
    methods=json.loads((D/('learned-methods.json' if a.learned else 'methods.json')).read_text())
    (D/'runs').mkdir(exist_ok=True)
    # Hash-identical control/candidate copies share one measurement.
    seen={}; unique=[]
    for name,source in methods.items():
        digest=h.sha(ROOT/source)
        if digest in seen:
            h.dump(D/(name+'-alias.json'),{'same_bytes_as':seen[digest],'source':source,'sha256':digest})
        else: seen[digest]=name;unique.append((name,source))
    with ThreadPoolExecutor(max_workers=2) as pool:
        records=list(pool.map(run,unique))
    h.dump(D/('learned-results.json' if a.learned else 'train-results.json'),records)
    assert all(r['exit_code']==0 for r in records), 'See retained failed attempt'

if __name__=='__main__':main()
