"""Print walk-forward totals and per-fold PnL from wf_sweep jsonl output.

usage: show.py <out.jsonl> [...]  [--sort]
"""
import argparse
import json


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='+')
    ap.add_argument('--sort', action='store_true')
    a = ap.parse_args()
    rows = []
    for fn in a.files:
        for line in open(fn):
            if not line.strip():
                continue
            r = json.loads(line)
            rows.append(r)
    if a.sort:
        rows.sort(key=lambda r: (r['total_pnl'] is None, -(r['total_pnl'] or 0)))
    print(f"{'name':30s} {'total':>10s} {'pen':>6s} {'+f':>3s}  folds                              fills   inv   dd")
    for r in rows:
        if r['total_pnl'] is None:
            print(f"{r['name']:30s} ERROR {[f.get('error','')[:60] for f in r['folds']]}")
            continue
        folds = ' '.join(f"{f['pnl']:>8.0f}" for f in r['folds'])
        fl = sum(f['fills'] for f in r['folds'])
        inv = max(abs(f['inventory']) for f in r['folds'])
        dd = max(f['drawdown_sampled'] for f in r['folds'])
        print(f"{r['name']:30s} {r['total_pnl']:>10.2f} {r['total_penalty']:>6.0f} {r['positive_folds']:>3d}  {folds}  {fl:>7d} {inv:>5d} {dd:>7.0f}")
    ok = [r for r in rows if r['total_pnl'] is not None]
    if ok:
        b = max(ok, key=lambda r: r['total_pnl'])
        print(f"\nbest: {b['name']} {b['total_pnl']:.2f}   (params {b['params']})")


if __name__ == '__main__':
    main()
