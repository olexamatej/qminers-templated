"""Build compact matched evidence without changing any immutable run."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
SKEW=Path('/tmp/qminers-r0-20261107-114338z-passive-inventory-skew/experiments/r0-20261107-114338z-passive-inventory-skew')
WINDOWS={5027441:'train',2299975026:'validation1',3449948819:'validation2'}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())

def collect():
    rows=[]
    for root in (HERE,SKEW):
        for r in sorted((root/'runs').iterdir()):
            if not (r/'result.json').exists():continue
            p=read(r/'provenance.json'); result=read(r/'result.json')
            if p['window']['end_us']==10027441:continue
            source=(r/'source.py').read_text()
            role='no_trade' if 'class NoTrade' in source else ('soft25' if 'self.soft_cap = 25' in source else 'soft50' if 'self.soft_cap = 50' in source else 'soft75' if 'self.soft_cap = 75' in source else 'maker')
            row=dict(experiment=root.name,run=r.name,role=role,window=WINDOWS[p['window']['start_us']],
                     source_sha256=sha(r/'source.py'),snapshot_sha256=sha(r/'strategy.py'),
                     result=result,runtime_s=read(r/'status.json')['elapsed_s'],
                     max_drawdown=read(r/'summary.json')['sampled_max_drawdown'],
                     diagnostics=read(r/'diagnostics.json'))
            rows.append(row)
    return rows

def compare(rows,candidate,baseline,window):
    c=next(r for r in rows if r['role']==candidate and r['window']==window)
    b=next(r for r in rows if r['role']==baseline and r['window']==window)
    paths=[(HERE if r['experiment']==HERE.name else SKEW)/'runs'/r['run'] for r in (b,c)]
    bp,cp=[read(p/'provenance.json') for p in paths]
    keys=('data','prefix','window','endpoint','settings','simulator_sha256','lock_sha256')
    for k in keys:assert bp[k]==cp[k], k
    assert all(r['diagnostics']['official_cli_result_parity'] for r in (b,c))
    return dict(window=window,baseline_experiment=b['experiment'],baseline_run=b['run'],
                candidate_experiment=c['experiment'],candidate_run=c['run'],
                delta_pnl=c['result']['pnl']-b['result']['pnl'],
                matched_keys=list(keys),branch_commits_may_differ=True)

if __name__=='__main__':
    rows=collect()
    maker=[compare(rows,'maker','no_trade',w) for w in WINDOWS.values()]
    skew=[compare(rows,'soft25','maker',w) for w in WINDOWS.values()]
    for root,links in ((HERE,maker),(SKEW,skew)):
        (root/'comparisons.json').write_text(json.dumps(links,indent=2)+'\n')
        (root/'metrics.json').write_text(json.dumps([r for r in rows if r['experiment']==root.name],indent=2)+'\n')
    print(json.dumps(dict(maker=maker,skew=skew),indent=2))
