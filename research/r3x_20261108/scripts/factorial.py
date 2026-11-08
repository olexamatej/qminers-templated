import json
from pathlib import Path
D = Path('/tmp/qm-paired')
cells = {'000': 'C003', '100': 'C006', '011': 'C005', '111': 'C008', '001': 'F001', '010': 'F010', '101': 'F101', '110': 'F110'}
def pnl(n, w):
    p = D / f'{n}_{w}.json'
    return json.loads(p.read_text())['result']['pnl'] if p.exists() else None
rows = {}
print('cell (DMR,A,B) name   train     val    WFΣ    folds')
for k, n in cells.items():
    tr, va = pnl(n, 'train'), pnl(n, 'val')
    fo = [pnl(n, f'f{i}') for i in range(1, 6)]
    wf = sum(fo) if None not in fo else None
    rows[k] = dict(train=tr, val=va, wf=wf, folds=fo)
    print(k, f'{n:6s}', f'{tr:9.0f}' if tr else '-', f'{va:8.0f}' if va else '-', f'{wf:7.0f}' if wf else '-', [round(x) if x else None for x in fo])
base = rows['000']
print('\nΔ vs C003:  cell  train   val    WF   folds won')
for k, r in rows.items():
    if k == '000' or None in (r['train'], r['val'], r['wf']): continue
    won = sum(1 for a, b in zip(r['folds'], base['folds']) if a > b)
    print(f'   {k} {cells[k]:5s} {r["train"]-base["train"]:7.0f} {r["val"]-base["val"]:6.0f} {r["wf"]-base["wf"]:6.0f}   {won}/5')
print('\nmain effects (avg on − avg off over the 4 pairs):')
for i, name in enumerate(['DMR', 'guardA touch-only', 'guardB precursor']):
    for m in ('train', 'val', 'wf'):
        d = [rows[k][m] - rows[k[:i] + '0' + k[i+1:]][m] for k in rows if k[i] == '1' and rows[k][m] is not None and rows[k[:i] + '0' + k[i+1:]][m] is not None]
        print(f'  {name:18s} {m:5s} n={len(d)} mean {sum(d)/len(d):7.0f}  each {[round(x) for x in d]}' if d else f'  {name} {m} -')
