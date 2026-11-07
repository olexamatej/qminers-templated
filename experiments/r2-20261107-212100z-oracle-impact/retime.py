"""Measure fixed IOC schedule timing edits in the actual native simulator."""
import argparse
import json
import pickle
import runpy
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from max_gain import CONFIG, sha256
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig
PARENT=runpy.run_path(str(Path(__file__).parent.parent/'r2-20261107-210700z-oracle-ioc/optimize.py'))

def shifted(schedule,times,offset):
    return [(max(0,min(len(times)-1,int(np.searchsorted(times,int(times[i])+offset,side='right'))-1)),s,p,q)
            for i,s,p,q in schedule]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--reference',type=Path,required=True);p.add_argument('--data',type=Path,required=True)
    p.add_argument('--label',required=True);p.add_argument('--offsets',type=int,nargs='+',required=True)
    a=p.parse_args();assert ExchangeSimulator.__module__=='simulator._engine_native'
    assert sha256(a.data)=='88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
    assert shifted([(0,1,100,2),(1,-1,101,2)],np.array([10,20]),0)==[(0,1,100,2),(1,-1,101,2)]
    schedule=runpy.run_path(str(a.reference))['SCHEDULE']
    with Path('/tmp/r2-oracle-dense-v1.pkl').open('rb') as f:times=pickle.load(f)['T']
    out=Path(__file__).parent/a.label;out.mkdir(exist_ok=False)
    (out/'request.json').write_text(json.dumps(dict(command=sys.argv,reference_sha256=sha256(a.reference),
        config=CONFIG,data_sha256=sha256(a.data),script_sha256=sha256(Path(__file__)),
        member='LufyCZ',model='gpt-6.1-sol',effort='high'),indent=2)+'\n')
    baseline=ExchangeSimulator(load_strategy_from_file(a.reference),SimulationConfig(**CONFIG)).run(a.data)
    for offset in [0]+a.offsets:
        target=out/f'offset-{offset}';target.mkdir()
        edited=shifted(schedule,times,offset)
        assert all(edited[j][0]<=edited[j+1][0] for j in range(len(edited)-1))
        source=target/'strategy.py';PARENT['export'](edited,source)
        result=ExchangeSimulator(load_strategy_from_file(source),SimulationConfig(**CONFIG)).run(a.data)
        if offset==0:assert result.model_dump()==baseline.model_dump()
        row=dict(offset_us=offset,result=result.model_dump(mode='json'),strategy_sha256=sha256(source))
        (target/'result.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
