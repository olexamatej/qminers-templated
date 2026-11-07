"""Local-only manifest -> causal export -> train ridge -> literal runtime export."""
import argparse
from bisect import bisect_right
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from finalization_tools.features import Features
from simulator.strategy import BaseStrategy
from simulator.simulator import ExchangeSimulator, SimulationConfig

spec = importlib.util.spec_from_file_location('window_harness', ROOT/'experiments/r0-20261107-114016z-validation-harness/harness.py')
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)


def write(path, value):
    with Path(path).open('x') as f:
        json.dump(value, f, indent=2, allow_nan=False)


def labels(times, mids, start, end, stale=10000):
    result = []
    for t in times:
        targets = (t+5000, t+55000)
        indices = [bisect_right(times, target)-1 for target in targets]
        valid = start <= t and targets[1] < end
        valid = valid and all(i >= 0 and target-times[i] <= stale and mids[i] is not None
                              for i, target in zip(indices, targets))
        result.append(mids[indices[1]]-mids[indices[0]] if valid else None)
    return result


def export(plan_path, segment, levels, output):
    plan = json.loads(Path(plan_path).read_text())
    if segment == 'final':
        raise ValueError('Final is closed; use a separately frozen evaluation protocol')
    data = plan['data']
    if str(data['path']).endswith('.gz'):
        raise ValueError('Decompress to plain CSV before preparing the plan; preserve archive hash separately')
    if h.sha(data['path']) != (data['archive_sha256'] or data['csv_sha256']):
        raise ValueError('Data hash changed')
    window = plan['windows'][segment]
    start, end = window['start_us'], window['end_us']+1
    records = []
    class Observer(BaseStrategy):
        def __init__(self):
            super().__init__()
            self.features = Features(levels)
        def on_order_book_change(self, snapshot, trades):
            value = self.features.update(snapshot, trades)
            mid = None
            if value is not None:
                b = max(o.price for o in snapshot.bids if o.owner == 'market')
                a = min(o.price for o in snapshot.asks if o.owner == 'market')
                mid = (a+b)/2
            records.append((snapshot.timestamp_us, mid, value))
    config = SimulationConfig(order_accept_delay_ms=5, public_depth=20, max_position=100,
        max_potential_position=1000, position_breach_penalty_per_second=10000)
    # Prefix from tape start warms signals; the original event order is retained.
    ExchangeSimulator(Observer(), config).run(Path(data['path']), end_us=end)
    targets = labels([r[0] for r in records], [r[1] for r in records], start, end)
    with Path(output).open('x', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['timestamp_us','label']+['x'+str(i) for i in range(3+6*(levels-1))])
        for (t, _, value), y in zip(records, targets):
            if value is not None and y is not None:
                writer.writerow([t,y,*value])
    write(str(output)+'.json', dict(plan=plan, segment=segment, levels=levels,
        csv_sha256=h.sha(output), label='mid(t+55ms)-mid(t+5ms); last observation <= target; stale<=10ms; censor empty/boundary',
        feature_source_sha256=h.sha(Path(__file__).with_name('features.py'))))


def fit(path, output):
    meta = json.loads(Path(str(path)+'.json').read_text())
    if meta['segment'] != 'train' or h.sha(path) != meta['csv_sha256']:
        raise ValueError('Fit requires unchanged train export')
    a = np.loadtxt(path, delimiter=',', skiprows=1, ndmin=2)
    if len(a) < 2 or not np.isfinite(a).all():
        raise ValueError('Need >=2 finite train rows')
    x,y = a[:,2:],a[:,1]
    mean, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale == 0] = 1
    z = (x-mean)/scale
    intercept = float(y.mean())
    coef = np.linalg.solve(z.T@z+np.eye(z.shape[1]), z.T@(y-intercept))
    # Independent single-feature ridge control, no model selection.
    qi = float(z[:,0]@(y-intercept)/(z[:,0]@z[:,0]+1))
    pred = z@coef+intercept
    scalar = np.array([intercept+sum(float(c)*(float(v)-float(m))/float(s)
                for c,v,m,s in zip(coef,row,mean,scale)) for row in x])
    np.testing.assert_allclose(pred, scalar, atol=1e-10, rtol=1e-10)
    write(output, dict(levels=meta['levels'], alpha=1.0, mean=mean.tolist(), scale=scale.tolist(),
        coefficients=coef.tolist(), intercept=intercept, train_export_sha256=h.sha(path),
        meta=meta, train_mse=dict(ridge=float(np.mean((pred-y)**2)), zero=float(np.mean(y*y)),
        qi=float(np.mean((intercept+qi*z[:,0]-y)**2))), qi_coefficient=qi,
        parity_max_abs=float(np.max(abs(pred-scalar)))))


def runtime(model_path, template, output, mode='ridge'):
    model = json.loads(Path(model_path).read_text())
    features = Path(__file__).with_name('features.py').read_text()
    source = Path(template).read_text()
    coef = model['coefficients']
    intercept = model['intercept']
    if mode == 'zero':
        coef, intercept = [0.0]*len(coef), 0.0
    if mode == 'qi':
        coef = [model['qi_coefficient']]+[0.0]*(len(coef)-1)
    source = source.replace('        self.last_signal = 0.0',
        '        self.last_signal = 0.0\n        self.features = Features('+repr(model['levels'])+')')
    begin = source.index('    def alpha(')
    end = source.index('    def on_order_book_change', begin)
    source = source[:begin]+f'''    def on_warmup(self, snapshot, trades):
        self.features.update(snapshot, trades)

    def alpha(self, snapshot, trades, bid, ask, bq, aq):
        value = self.features.update(snapshot, trades)
        if value is None:
            return 0.0
        prediction = {intercept!r} + sum(c*(v-m)/s for c,v,m,s in zip(
            {tuple(coef)!r}, value, {tuple(model['mean'])!r}, {tuple(model['scale'])!r}))
        return max(-2.5, min(2.5, prediction))

'''+source[end:]
    # Observe empty books too, exactly as offline exporter does.
    source = source.replace("        if not bids or not asks or bids[0].price >= asks[0].price:\n", "        if not bids or not asks or bids[0].price >= asks[0].price:\n            self.features.update(snapshot, trades)\n")
    # Remove original no-op warmup, keeping one implementation.
    source = source.replace('    def on_warmup(self, snapshot, trades):\n        pass\n\n','')
    with Path(output).open('x') as f:
        f.write(features+'\n'+source)


def score(model_path, features_path, output):
    model=json.loads(Path(model_path).read_text())
    meta=json.loads(Path(str(features_path)+'.json').read_text())
    if meta['segment']=='final' or meta['levels']!=model['levels']:
        raise ValueError('Incompatible features or closed final')
    if h.sha(features_path)!=meta['csv_sha256'] or meta['plan']!=model['meta']['plan']:
        raise ValueError('Changed export or different dataset/splits')
    a=np.loadtxt(features_path,delimiter=',',skiprows=1,ndmin=2)
    z=(a[:,2:]-model['mean'])/model['scale']; y=a[:,1]
    pred=z@model['coefficients']+model['intercept']
    qi=model['intercept']+model['qi_coefficient']*z[:,0]
    write(output,dict(segment=meta['segment'], rows=len(y), mse=dict(
        ridge=float(np.mean((pred-y)**2)),zero=float(np.mean(y*y)),qi=float(np.mean((qi-y)**2)))))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='action', required=True)
    m = sub.add_parser('prepare'); m.add_argument('data'); m.add_argument('output'); m.add_argument('--origin', required=True); m.add_argument('--round', required=True); m.add_argument('--access',required=True); m.add_argument('--archive')
    e = sub.add_parser('export'); e.add_argument('plan'); e.add_argument('segment',choices=['train','validation1','validation2']); e.add_argument('output'); e.add_argument('--levels',type=int,choices=[1,3],default=1)
    f = sub.add_parser('fit'); f.add_argument('features'); f.add_argument('output')
    q = sub.add_parser('score'); q.add_argument('model'); q.add_argument('features'); q.add_argument('output')
    r = sub.add_parser('runtime'); r.add_argument('model'); r.add_argument('template'); r.add_argument('output'); r.add_argument('--mode',choices=['ridge','zero','qi'],default='ridge')
    a = p.parse_args()
    if a.action == 'prepare':
        plan = h.make_plan(h.manifest(a.data,a.origin,a.round)); plan['data']['access']=a.access
        if (ROOT/'experiments/datasets'/(plan['data']['csv_sha256']+'.json')).exists():
            raise ValueError('Dataset already locked in repository; reuse registered splits instead of making new ones')
        if a.archive:
            import gzip
            with gzip.open(a.archive,'rb') as archive:
                digest=hashlib.file_digest(archive,'sha256').hexdigest()
            if digest!=plan['data']['csv_sha256']:
                raise ValueError('Archive content differs from CSV')
            plan['data']['original_archive']={'path':str(Path(a.archive).resolve()),'sha256':h.sha(a.archive)}
        plan['trial_budget']={'ridge_alpha':1.0,'fits_per_feature_family':1,'final':'closed'}
        write(a.output, plan)
    elif a.action == 'export': export(a.plan,a.segment,a.levels,a.output)
    elif a.action == 'fit': fit(a.features,a.output)
    elif a.action == 'score': score(a.model,a.features,a.output)
    else: runtime(a.model,a.template,a.output,a.mode)

if __name__ == '__main__': main()
