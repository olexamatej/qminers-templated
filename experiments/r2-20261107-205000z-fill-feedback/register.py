"""Freeze the preregistered feedback grid as standalone uploads and immutable candidates."""
import itertools
import json
from pathlib import Path
import re
from experiment_tools.store import Store

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
ID=HERE.name
DATASET='88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'


def main():
    store=Store(ROOT)
    store.add_hypothesis(dict(id=ID,revision=1,
        claim='Causal fill-feedback quote edges improve the volatility-gated HB5-R2 parent.',
        rationale='Matured action-conditioned markouts identify remaining adverse selection; bound adjustments and protect reduction quotes.',
        success_criterion='PnL>=max(1.05*baseline,baseline+1000), >=3 paired wins, >=4 positive folds, penalty<=baseline+500, max fold DD<=1.10*baseline.'))
    source=(HERE/'strategy.py').read_text()
    uploads=HERE/'uploads';uploads.mkdir()
    configs=[('baseline','baseline.py',{}),('parity','strategy.py',{})]
    for horizon,memory,gain,increasing in itertools.product((250_000,1_000_000,3_000_000),(500,2000,8000,32000),(.25,.5,1.0,2.0),(False,True)):
        name=f'fill-h{horizon//1000}-n{memory}-g{int(gain*100)}-s{int(increasing)}'
        params=dict(FB_HORIZON_US=horizon,FB_MEMORY_LOTS=memory,FB_GAIN=gain,FB_INCREASING_ONLY=increasing)
        configs.append((name,None,params))
    manifest=[]
    for name,filename,params in configs:
        if filename is None:
            changed=source
            for key,value in params.items():
                changed,count=re.subn(rf'(?m)^    {key} = [^\n]+$',f'    {key} = {value!r}',changed)
                assert count==1,key
            filename=f'uploads/{name}.py';(HERE/filename).write_text(changed)
        path=(HERE/filename).relative_to(ROOT).as_posix()
        candidate=store.add_candidate(dict(candidate=f'{ID}-{name}',hypothesis_revision=f'{ID}-r1',dataset=DATASET,strategy=path))
        manifest.append(dict(name=name,params=params,candidate=candidate.candidate,strategy=path,sha256=candidate.source_sha256[path]))
    assert len(manifest)==98
    (HERE/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('Registered',len(manifest),'unique configurations')

if __name__=='__main__':main()
