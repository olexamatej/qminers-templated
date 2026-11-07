"""Track G runner: configs x MIX levels x windows -> results.jsonl + compact table.

usage: run.py NAME 'JSON {label: params}' [--mix 0,0.2,1] [--win c,b] [--slowmix same|0]
MIX level L sets MIX=L (1 s horizon truth) and, if the config uses a slow signal, SLOW_MIX=L.
"""
import json, sys, time
sys.path.insert(0, '/home/dev/projects/personal/qm-mmpush/experiments/r1-20261107-144000z-push-1m/research')
from harness import run_many

STRAT = '/tmp/push1m/G/gpol.py'
OBS = {'a': '/tmp/push1m/E/obs_a.npz', 'b': '/tmp/push1m/E/obs_b.npz', 'c': '/tmp/push1m/E/obs_c.npz'}
BASE = {'a': 106106, 'b': 113042, 'c': 117003}


def main():
    name = sys.argv[1]
    cfgs = json.loads(sys.argv[2])
    mixes = [0.0, 0.2, 1.0]
    wins = ['c', 'b']
    strat = STRAT
    lat = None
    for a in sys.argv[3:]:
        if a.startswith('--mix='):
            mixes = [float(v) for v in a[6:].split(',')]
        elif a.startswith('--win='):
            wins = a[6:].split(',')
        elif a.startswith('--lat='):
            lat = float(a[6:])
        elif a.startswith('--strat='):
            strat = a[8:]
    jobs = []
    for label, p in cfgs.items():
        for L in mixes:
            for w in wins:
                params = dict(p)
                if L:
                    params['MIX'] = L
                    params['OBS_PATH'] = OBS[w]
                    if params.get('_slow', 0) or 'SLOW_H_US' in params or params.get('LIM_K') or params.get('FLIP') or params.get('TAKE_SLOW_TH'):
                        params['SLOW_MIX'] = L
                    if params.get('FAIR_KF'):
                        params['FAST_MIX'] = L
                params.pop('_slow', None)
                jobs.append({'strategy': strat, 'params': params, 'window': w, **({'latency_ms': lat} if lat is not None else {}),
                             'tag': f'{name}|{label}|{L}|{w}'})
    t0 = time.time()
    res = run_many(jobs, 3)
    with open('/tmp/push1m/G/results.jsonl', 'a') as fh:
        for r in res:
            fh.write(json.dumps(r) + '\n')
    for r in res:
        n, label, L, w = r['tag'].split('|')
        if 'error' in r:
            print(label, L, w, 'ERROR', r['error'][:600]); continue
        print(f"{label:<28} mix={L:<4} {w} pnl={r['pnl']:>9.0f} ({r['pnl']/BASE[w]-1:+.1%}) pen={r['breach_penalty']:>6.0f} "
              f"vol={r['traded_volume']:>7} q50={r['abs_inventory_q50']:>3} takes={r.get('stats',{}).get('takes')} t={r['runtime_s']}")
    print('elapsed', round(time.time() - t0))


main()
