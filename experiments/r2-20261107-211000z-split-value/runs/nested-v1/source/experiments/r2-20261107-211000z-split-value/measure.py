"""Preregistered nested selector comparison; no global protocol/manifest changes."""
import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np
from experiment_tools import hb25
from experiment_tools.evaluation import EvaluationSpec, make_plan
from experiment_tools.models import Dataset
from experiment_tools.runner import environment
from experiment_tools.store import digest, json_bytes, publish
from experiment_tools.time_splits import Fold
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator

ID = Path(__file__).parent.name
HASH = '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
GRID = (0., .375, .75, 1.125, 1.5)
START, END = 67, 5999996014
DATA = ROOT / 'data/snapshots' / (HASH + '.csv')
REPORT = ROOT / 'experiments' / ID
OUT = REPORT / 'runs' / 'nested-v1'
CACHE = ROOT / 'logs' / ID / 'features'
SOURCE = ROOT / 'strategies/hybrid_mm_hb5.py'


def write(path, value):
    publish(path, json_bytes(value))


def tie(k):
    return (abs(k-.75), k)


def winner(scores):
    return min(GRID, key=lambda k: (-scores[k], *tie(k)))


def fitted(cutoff):
    directory = OUT / 'fits' / str(cutoff)
    if not (directory / 'fit.json').exists():
        fold = Fold('expanding', 1, ((START, cutoff),), (cutoff, cutoff+1))
        hb25.fit(fold, CACHE, directory)
    fit = json.loads((directory / 'fit.json').read_text())
    assert fit['fold']['training'] == [[START, cutoff]]
    assert fit['information_intervals_contained']
    z = np.load(CACHE / 'labels.npz')
    mask = (z['information_start'] >= START) & (z['information_end'] < cutoff) & z['label_available']
    assert mask.sum() == fit['training_rows']
    assert np.all(z['information_end'][mask] < cutoff)
    return fit


def replay(name, k, lo, hi, fit, role):
    directory = OUT / name / ('k' + str(k))
    if (directory / 'outcome.json').exists():
        old = json.loads((directory / 'outcome.json').read_text())
        assert old['status'] == 'completed'
        return old
    request = {'protocol':'nested-selection-r2-v1', 'role':role, 'fair_k':k,
               'score_us':[lo,hi], 'fit_cutoff_us':fit['fold']['training'][0][1],
               'fit_mask_sha256':fit['mask_sha256'], 'coef':fit['coef'], 'intercept':fit['intercept'],
               'data_sha256':HASH, 'strategy_sha256':digest(SOURCE),
               'config':hb25.config().model_dump(mode='json'), 'account':'new-account-market-prefix-replay',
               'backend':ExchangeSimulator.__module__}
    if role != 'resubstitution':
        assert request['fit_cutoff_us'] <= lo
    write(directory / 'request.json', request)
    began = time.monotonic()
    strategy = load_strategy_from_file(SOURCE)
    strategy.FAIR_K = k
    strategy.COEF = tuple(fit['coef'])
    strategy.INTERCEPT = fit['intercept']
    assert strategy.FAIR_K_S2 == .3
    sim = ExchangeSimulator(strategy, hb25.config())
    result = sim.run(DATA, start_us=lo, end_us=hi)
    metrics = result.model_dump(mode='json')
    points = sim.pnl_curve(result.pnl)
    peak = dd = 0.
    for _, pnl in points:
        peak = max(peak,pnl)
        dd = max(dd,peak-pnl)
    assert abs(metrics['pnl'] - (metrics['cash'] + metrics['inventory']*metrics['mark_price'] - metrics['breach_penalty'])) < 1e-6
    assert np.isfinite(metrics['pnl'])
    write(directory / 'result.json', metrics)
    write(directory / 'metadata.json', {'measured_events':sim.measured_events,
          'last_event_us':sim.last_event_us,'actual_end_us':sim.current_ts_us})
    with (directory / 'pnl.csv').open('x',newline='') as stream:
        w=csv.writer(stream); w.writerow(('timestamp_us','pnl')); w.writerows(points)
    outcome = {'status':'completed','pnl':metrics['pnl'],'penalty':metrics['breach_penalty'],
               'drawdown_sampled':dd,'fills':metrics['fills'],'volume':metrics['traded_volume'],
               'runtime_seconds':time.monotonic()-began,'exit_code':0, 'receipt':str(directory.relative_to(REPORT))}
    write(directory / 'outcome.json',outcome)
    print(name, k, round(outcome['pnl'],2), flush=True)
    return outcome


def main():
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    assert digest(DATA) == HASH
    assert digest(SOURCE) == 'f2747b98c75305e9d73efcecb9fdb62bce862259ee73be3e5bfa43cc7609bd58'
    if not (OUT/'request.json').exists():
        files = [*sorted((ROOT/'simulator').glob('*.py')), *sorted((ROOT/'simulator').glob('*.pyx')),
                 *sorted((ROOT/'simulator').glob('*.pxd')), *sorted((ROOT/'simulator').glob('*.pxi')),
                 *sorted((ROOT/'experiment_tools').glob('*.py')), SOURCE, Path(__file__), ROOT/'build_native.py',ROOT/'pyproject.toml',ROOT/'uv.lock']
        hashes={str(p.relative_to(ROOT)):digest(p) for p in files}
        for p in files:
            target=OUT/'source'/p.relative_to(ROOT); target.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(p,target)
        write(OUT/'request.json',{'grid':GRID,'outer_cutoffs_us':[3600000000,4800000000],
              'protocol':'nested-selection-r2-v1','attribution':{'member':'Dominik Huml','model':'gpt-6.1-sol','effort':'medium'},
              'environment':environment(),'git_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
              'command':sys.argv,'source_sha256':hashes,'data_sha256':HASH})
    if not (CACHE/'labels.npz').exists():
        print('Preparing all-R2 causal feature arrays; fits use strict prefix masks.',flush=True)
        hb25.prepare(DATA,CACHE,END)
    dataset=Dataset.model_validate(json.loads((ROOT/'experiments/datasets'/ (HASH+'.json')).read_text()))
    outer=[]
    for cutoff,test_end in ((3600000000,4800000000),(4800000000,END)):
        prefix_minutes=cutoff//60000000
        prefix=dataset.model_copy(update={'segments':[dataset.segments[0].model_copy(update={'end_us':cutoff})]})
        plan=make_plan(prefix,EvaluationSpec())
        fits=[fitted(f.training[0][1]) for f in plan]
        full_fit=fitted(cutoff)
        scores={k:0. for k in GRID}
        for i,(fold,fit) in enumerate(zip(plan,fits),1):
            for k in GRID:
                row=replay(f'prefix{prefix_minutes}/inner{i}',k,*fold.validation,fit,'walk-forward')
                scores[k]+=row['pnl']
        resub={k:replay(f'prefix{prefix_minutes}/resub',k,START,cutoff,full_fit,'resubstitution')['pnl'] for k in GRID}
        selected={'resubstitution':winner(resub),'walk_forward':winner(scores),'fixed_baseline':.75}
        write(OUT/f'prefix{prefix_minutes}'/'selection.json',{'cutoff_us':cutoff,'walk_forward_scores':scores,
              'resubstitution_scores':resub,'selected':selected,'tie_break':'closest to .75, then smaller',
              'selection_reads_outer_results':False})
        # Seal the selection receipt before any outer-window result is computed/read.
        later={k:replay(f'prefix{prefix_minutes}/outer',k,cutoff,test_end,full_fit,'outer') for k in GRID}
        outer.append({'prefix_minutes':prefix_minutes,'selected':selected,
                      'next_window':{name:later[k] for name,k in selected.items()},
                      'all_candidate_next_pnl':{k:later[k]['pnl'] for k in GRID},
                      'walk_forward_scores':scores,'resubstitution_scores':resub})
        print('SELECTION',json.dumps(outer[-1]),flush=True)
    all_fit=fitted(END)
    full={k:replay('full100/resub',k,START,END,all_fit,'resubstitution') for k in GRID}
    total={name:sum(x['next_window'][name]['pnl'] for x in outer) for name in ('resubstitution','walk_forward','fixed_baseline')}
    report={'protocol':'nested-selection-r2-v1','outer':outer,'next_window_totals':total,
            'full100_in_sample':full,'full100_in_sample_winner':winner({k:v['pnl'] for k,v in full.items()}),
            'all_data_previously_exposed':True,'private_evidence':False}
    write(OUT/'summary.json',report)
    assert digest(DATA)==HASH
    for name,h in json.loads((OUT/'request.json').read_text())['source_sha256'].items():
        assert digest(ROOT/name)==h, name
    print('COMPLETE',json.dumps(total),flush=True)


if __name__=='__main__':
    main()
