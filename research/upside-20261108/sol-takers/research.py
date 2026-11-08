import argparse, ast, csv, hashlib, json, math, statistics, subprocess, time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('/tmp/r4-upside-sol-takers-20261108')
REPO = Path('/tmp/qminers-clean-round4')
BASE = Path('/tmp/r4-upside-parent-20261108/baseline.py')
BASE_RUN = Path('/tmp/r4-upside-jump-20261108/baseline-run')
ATTRIBUTION = {'member': 'research sub-agent / sol-takers', 'model': 'gpt-6.1-sol', 'reasoning_effort': 'high'}

HELPER = '''    def _wide_take_sign(self, spread, signal, gated):
        sign = self._wide_raw_sign(spread, signal, gated)
        if self.WIDE_CONFIRM_US:
            if sign != self.wide_direction:
                self.wide_direction = sign
                self.wide_since = self.now_us()
            if not sign or self.now_us() - self.wide_since < self.WIDE_CONFIRM_US:
                return 0
        return sign

    def _wide_raw_sign(self, spread, signal, gated):
        if spread < 2 or spread > self.WIDE_SPREAD or (gated and not self.WIDE_GATED):
            return 0
        if self.WIDE_CAL and self.cal_r < self.CAL_RMIN:
            return 0
        if self.WIDE_MODE == 1:
            signal = self.opf / self.NP_SCALE
        sign = 1 if signal > 0 else -1
        if self.WIDE_REDUCE and sign * self.inv >= 0:
            return 0
        if sign * self.opf < self.WIDE_OPF:
            return 0
        if self.WIDE_FV and sign * self.fv_signal <= 0:
            return 0
        threshold = max(self.WIDE_TH, (spread * 0.5 + self.WIDE_BUDGET) / self.NP_SCALE)
        if abs(signal) <= threshold:
            return 0
        return sign

'''

DEFAULT = dict(WIDE_SPREAD=2, WIDE_TH=1.2, WIDE_BUDGET=2.0, WIDE_OPF=1.0,
               WIDE_GATED=False, WIDE_CAL=True, WIDE_MODE=0, WIDE_REDUCE=False,
               WIDE_FV=False, WIDE_QTY=100, WIDE_COOL=200_000, WIDE_TSL=70_000,
               WIDE_CONFIRM_US=0, wide_direction=0, wide_since=0)

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def generate(params):
    text = BASE.read_text()
    if 'WIDE_CONFIRM_US' not in params:
        params = params | {'WIDE_CONFIRM_US': 0}
    constants = ''.join(f'    {k} = {v!r}\n' for k,v in params.items())
    text = text.replace('    MAX_POS = 100\n', constants + '\n    MAX_POS = 100\n', 1)
    old = '        self._side(1, buy, b1)\n'
    new = '''        wide_sign = self._wide_take_sign(spread, t_pred, gated)
        if (self.unwind_id is None and spread >= 2
                and now - self.last_take_us >= self.WIDE_COOL
                and now - self.last_chg_us >= self.WIDE_TSL):
            if wide_sign and (aq if wide_sign > 0 else bq) >= self.OPPQ_LO:
                wide_qty = self.WIDE_QTY
                if self.WIDE_REDUCE:
                    wide_qty = min(wide_qty, -wide_sign * self.inv)
                self._take(wide_sign, a1 if wide_sign > 0 else b1, now,
                           wide_qty)
        self._side(1, buy, b1)
'''
    assert text.count(old) == 1
    text = text.replace(old, new)
    text = text.replace('    def _take(self, sign, price, now):', HELPER + '    def _take(self, sign, price, now, size=None):')
    text = text.replace('qty = min(self.TAKE_MAX, self.MAX_POS - sign * self.inv - expo)',
                        'qty = min(self.TAKE_MAX if size is None else size, self.MAX_POS - sign * self.inv - expo)')
    ast.parse(text)
    return text

def curve(path):
    with (path / 'pnl.csv').open() as f:
        return [(float(r['elapsed_s']),float(r['pnl'])) for r in csv.DictReader(f)]

def summarize(out):
    result=json.loads((out/'result.json').read_text()); a=curve(out); b=curve(BASE_RUN)
    assert len(a)==len(b) and all(x[0]==y[0] for x,y in zip(a,b))
    assert a[-1][0] > 5999 and abs(a[-1][1]-result['pnl'])<1e-6
    delta=[x[1]-y[1] for x,y in zip(a,b)]
    def at(t): return delta[max(i for i,p in enumerate(a) if p[0]<=t)]
    def diffs(step):
        vals=[at(t) for t in range(0,6000,step)]+[delta[-1]]
        return [y-x for x,y in zip(vals,vals[1:])]
    blocks=diffs(60); sd=statistics.stdev(blocks)
    peak=a[0][1]; dd=0
    for _,v in a: peak=max(peak,v);dd=max(dd,peak-v)
    return dict(metrics=result, delta=delta[-1], delta_pct=100*delta[-1]/b[-1][1],
                block_60s_t=statistics.mean(blocks)/(sd/math.sqrt(len(blocks))) if sd else None,
                block_60s_delta=blocks, temporal_fifths_delta=diffs(1200),
                delta_without_best_60s=delta[-1]-max(blocks), sampled_1s_drawdown=dd,
                curve=str(out/'pnl.csv'),result=str(out/'result.json'), full_curve_points=len(a),
                final_elapsed_s=a[-1][0], final_curve_matches=True)

def run(name, claim, overrides):
    params=DEFAULT|overrides
    source=ROOT/(name+'.py'); source.write_text(generate(params));out=ROOT/(name+'-run')
    receipt=dict(name=name, hypothesis=claim, params=params, attribution=ATTRIBUTION,
                 source=str(source), source_sha256=sha(source), baseline_sha256=sha(BASE),
                 data_sha256='61c0b6d149e5e50806f1b09ba17fa69ac3e5d8d2cf884d6f11ce17b833af8a56',
                 preregistered_at=datetime.now(timezone.utc).isoformat(),scope='all R4 public rows TRAIN, continuous replay')
    receipt_path=ROOT/(name+'.json');receipt_path.write_text(json.dumps(receipt,indent=2))
    print('attribution:',json.dumps(ATTRIBUTION),flush=True)
    print('preregistered',name,json.dumps(params),flush=True)
    cmd=[str(REPO/'.venv/bin/python'),'evaluate.py',str(source),'data/round4_public.csv','--output',str(out)]
    receipt['command']=cmd; start=time.monotonic()
    with (ROOT/(name+'.stdout')).open('w') as log:
        proc=subprocess.run(cmd,cwd=REPO,stdout=log,stderr=subprocess.STDOUT)
    receipt.update(exit_code=proc.returncode,wall_seconds=time.monotonic()-start,
                   source_unchanged=sha(source)==receipt['source_sha256'])
    if proc.returncode==0:receipt.update(summarize(out))
    receipt_path.write_text(json.dumps(receipt,indent=2))
    with (ROOT/'attempts.jsonl').open('a') as f:f.write(json.dumps(receipt)+'\n')
    print(json.dumps({k:v for k,v in receipt.items() if k not in ['block_60s_delta','command']},indent=2),flush=True)
    return receipt

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('name');p.add_argument('claim');p.add_argument('--params',default='{}')
    args=p.parse_args();run(args.name,args.claim,json.loads(args.params))
