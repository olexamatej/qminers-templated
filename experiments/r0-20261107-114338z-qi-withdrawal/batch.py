"""Bounded preregistered QI sweep, with train-only selection."""
import argparse
import json
from pathlib import Path
import research as r
P=Path(__file__).resolve().parent

def prepare(soft):
    source=(P/'strategy-template.py').read_text().replace('self.soft_cap = 0','self.soft_cap = '+str(soft))
    thresholds=json.loads((P/'thresholds.json').read_text())
    variants=P/'variants';variants.mkdir(exist_ok=True)
    (variants/'off.py').write_text(source.replace('QI_ENABLED = True','QI_ENABLED = False'))
    base=(P/'baseline03-frozen.py').read_text().replace('self.soft_cap = 0','self.soft_cap = '+str(soft))
    base=base.replace('class PassiveMaker(BaseStrategy):','ACTIVE_START_US = 0\n\nclass PassiveMaker(BaseStrategy):')
    base=base.replace('        # Aggregate individual market orders at each best market level.','        if snapshot.timestamp_us < ACTIVE_START_US:\n            return\n        # Aggregate individual market orders at each best market level.')
    (variants/'baseline.py').write_text(base)
    for n,t in enumerate(thresholds,1):
        text=source.replace('TAU_OFF = -0.2','TAU_OFF = '+repr(t['off'])).replace('TAU_ADD = 0.0','TAU_ADD = '+repr(t['add']))
        (variants/f'pair{n}.py').write_text(text)
    r.dump(P/'configuration.json',dict(soft_cap=soft,thresholds=thresholds,baseline_raw_sha256=r.sha(P/'baseline03-frozen.py'),
                                     baseline_source_sha256=r.sha(variants/'baseline.py'),off_sha256=r.sha(variants/'off.py')))

def train():
    for name in ('baseline','off','pair1','pair2','pair3'):
        runid='train-'+name
        r.run('train',P/'variants'/f'{name}.py',runid,None if name=='baseline' else 'train-baseline')
    a=json.loads((P/'runs/train-baseline/result.json').read_text());b=json.loads((P/'runs/train-off/result.json').read_text())
    assert a==b,'Own-off differs from exact baseline'
    trials=[json.loads((P/f'runs/train-pair{i}/result.json').read_text())['pnl'] for i in (1,2,3)]
    winner=max(range(3),key=lambda n:trials[n])+1
    r.dump(P/'selection.json',dict(train_pnl=trials,winner=winner,criterion='max train PnL; first pair on tie',
                                  selected_source_sha256=r.sha(P/f'variants/pair{winner}.py')))
    (P/'candidate.py').write_text((P/f'variants/pair{winner}.py').read_text())

def validate():
    chosen=json.loads((P/'selection.json').read_text())
    assert r.sha(P/'candidate.py')==chosen['selected_source_sha256']
    for window in ('validation1','validation2'):
        for name,source in (('no-trade',P/'no_trade.py'),('baseline',P/'variants/baseline.py'),('off',P/'variants/off.py'),('candidate',P/'candidate.py')):
            r.run(window,source,window+'-'+name,None if name=='baseline' else window+'-baseline')
        assert json.loads((P/f'runs/{window}-baseline/result.json').read_text())==json.loads((P/f'runs/{window}-off/result.json').read_text())
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','train','validate']);p.add_argument('--soft',type=int);a=p.parse_args()
    if a.action=='prepare':prepare(a.soft)
    elif a.action=='train':train()
    else:validate()
