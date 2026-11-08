"""Track AA runner: configs x windows -> results.jsonl + compact table.
usage: run.py NAME 'JSON {label: params}' [--win=a,b,c] [--lat=10] [--strat=path] [--old] [--w=2]
"""
import json, os, sys, time
OLD = '/home/dev/projects/personal/qminers-templated/data/snapshots/dd4e00e281abe50c9a19e16c147ccbc0b5b69835fee567f00136402ef1e01d08.csv'
if '--old' in sys.argv:
    os.environ['PUSH1M_DATA'] = OLD
sys.path.insert(0, '/home/dev/projects/personal/qm-mmpush/experiments/r1-20261107-144000z-push-1m/research')
from harness import run_many

STRAT = '/tmp/push1m/AA/aapol.py'
BASE = {'a': 153425, 'b': 145979, 'c': 143855, 'all': 295882}
BSUM = 153425 + 145979 + 143855


def main():
    name = sys.argv[1]
    cfgs = json.loads(sys.argv[2])
    wins = ['a', 'b', 'c']
    strat = STRAT
    lat = None
    w = 2
    for a in sys.argv[3:]:
        if a.startswith('--win='):
            wins = a[6:].split(',')
        elif a.startswith('--lat='):
            lat = float(a[6:])
        elif a.startswith('--strat='):
            strat = a[8:]
        elif a.startswith('--w='):
            w = int(a[4:])
    if '--old' in sys.argv:
        wins = ['all']
    jobs = []
    for label, p in cfgs.items():
        for win in wins:
            jobs.append({'strategy': strat, 'params': dict(p), 'window': win,
                         **({'latency_ms': lat} if lat is not None else {}),
                         'tag': f'{name}|{label}|{win}|{lat or 5}|{"old" if "--old" in sys.argv else "r1"}'})
    t0 = time.time()
    res = run_many(jobs, w)
    with open('/tmp/push1m/AA/results.jsonl', 'a') as fh:
        for r in res:
            fh.write(json.dumps(r) + '\n')
    sums = {}
    for r in res:
        n, label, win, L, tape = r['tag'].split('|')
        if 'error' in r:
            print(label, win, 'ERROR', r['error'][:1500]); continue
        sums[label] = sums.get(label, 0) + r['pnl']
        st = r.get('stats', {})
        b = BASE.get(win) if lat is None else None
        rel = f"({r['pnl']-b:+7.0f})" if b else ''
        print(f"{label:<28} {win:<3} pnl={r['pnl']:>9.0f} {rel} pen={r['breach_penalty']:>6.0f} "
              f"vol={r['traded_volume']:>7} takes={st.get('takes')} tv={st.get('take_vol')} blk={r['blocks']} t={r['runtime_s']}", flush=True)
    if len(wins) > 1:
        for k, v in sums.items():
            print(f'SUM {k:<28} {v:>9.0f}' + (f' ({v-BSUM:+.0f})' if wins == ['a', 'b', 'c'] and lat is None else ''))
    print('elapsed', round(time.time() - t0))


if __name__ == '__main__':
    main()
