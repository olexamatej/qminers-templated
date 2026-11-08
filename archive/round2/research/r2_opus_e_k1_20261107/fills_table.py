"""Task 1 table: lots and markouts by bucket, 5-fold WF sums and per fold (TSL0, noimp, noflip, K1)."""
import json
from pathlib import Path
R = Path(__file__).resolve().parent / 'results'
C = ['take', 'passive', 'p_s1', 'p_s2', 'p_s3p', 'p_s2p_improve', 'p_s2p_touch', 'p_s2p_behind', 'p_vhi_red',
     'p_vhi_nonred', 'p_vhi_flipx', 'p_vlo_red', 'p_flipx']
N = ('tsl0', 'noimp', 'noflip', 'k1')
rs = {n: [json.loads((R / f'{n}__wf{k}.json').read_text()) for k in range(1, 6)] for n in N}
print('## 5-fold WF součty (loty | mo1s | mo5s | mo30s celkem; /lot v závorce)')
print('| bucket | ' + ' | '.join(N) + ' |')
print('|---|' + '---|' * len(N))
for c in C:
    cells = []
    for n in N:
        lots = sum(r['b'][c]['lots'] for r in rs[n])
        m = [sum(r['b'][c][h] for r in rs[n]) for h in ('mo1s', 'mo5s', 'mo30s')]
        cells.append(f"{lots:,.0f} / {m[0]:+,.0f} / {m[1]:+,.0f} / {m[2]:+,.0f} ({(m[2] / lots if lots else 0):+.2f})")
    print(f'| {c} | ' + ' | '.join(cells) + ' |')
print('\n## Per fold: PnL, improve lots, vhi_red lots, vhi flipx lots, time spread>=2, time vhi (TSL0)')
for k in range(5):
    t = rs['tsl0'][k]
    row = [f"F{k + 1}"]
    for n in N:
        r = rs[n][k]
        row.append(f"{n} {r['pnl']:+.0f} imp {r['b']['p_s2p_improve']['lots']:.0f} vr {r['b']['p_vhi_red']['lots']:.0f} fx {r['b']['p_vhi_flipx']['lots']:.0f}")
    row.append(f"s2p {t['b']['time']['s2p']:.3f} vhi {t['b']['time']['vhi']:.3f}")
    print(' ; '.join(row))
