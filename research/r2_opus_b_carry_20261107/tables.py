"""Delta tables HB5 -> TSL0 -> VOL21 from decomp JSON: components, categories, volume-vs-rate split (diagnostic)."""
import json, sys
R = {r['dir'].split('/')[-1].replace('refit-', ''): r for r in json.load(open(sys.argv[1]))}
FOLDS = [k for k in ('f1', 'f2', 'f3') if f'hb5-{k}' in R]
STEPS = [('hb5', 'tsl0'), ('tsl0', 'vol21')]


def comp(r):
    y1 = r['young']['1s']
    return {'PnL': r['pnl'], 'edge': r['edge'], 'jump': r['jump'], 'post1s': y1, 'carry>1s': r['mtm'] - y1,
            'MTM': r['mtm'], 'term-pen': r['terminal'] - r['penalty'], 'lots': r['lots'],
            'MTM_flagon': r['mtm_hi'], 'MTM_flagoff': r['mtm_lo']}


print('## components (levels)')
for k in FOLDS:
    for v in ('hb5', 'tsl0', 'vol21'):
        c = comp(R[f'{v}-{k}'])
        print(k, v.ljust(6), ' '.join(f'{a}={b:9.0f}' for a, b in c.items()))
print('## deltas')
for k in FOLDS:
    for a, b in STEPS:
        ca, cb = comp(R[f'{a}-{k}']), comp(R[f'{b}-{k}'])
        print(k, f'{a}->{b}'.ljust(11), ' '.join(f'{x}={cb[x]-ca[x]:+8.0f}' for x in ca))
print('## by category: lots and per-lot (edge, jump, post1s) ; volume-vs-rate split of fill-attributed (edge+jump+post1s)')
for k in FOLDS:
    for a, b in STEPS:
        ra, rb = R[f'{a}-{k}'], R[f'{b}-{k}']
        tot_vol = tot_rate = 0
        for c in ('p_inc', 'p_red', 'take', 'unwind'):
            for g in ('hi', 'lo'):
                xa, xb = ra['by'][f'{c}/{g}'], rb['by'][f'{c}/{g}']
                fa = xa['edge'] + xa['jump'] + xa['y1s']
                fb = xb['edge'] + xb['jump'] + xb['y1s']
                ra_ = fa / xa['lots'] if xa['lots'] else 0
                rb_ = fb / xb['lots'] if xb['lots'] else 0
                dvol = (xb['lots'] - xa['lots']) * ra_
                drate = xb['lots'] * (rb_ - ra_)
                tot_vol += dvol; tot_rate += drate
                if abs(fb - fa) > 1500 or abs(xb['lots'] - xa['lots']) > 3000:
                    pl = lambda x: (f"{x['lots']:6.0f} e{x['edge']/max(1,x['lots']):+.2f} j{x['jump']/max(1,x['lots']):+.2f} "
                                    f"p{x['y1s']/max(1,x['lots']):+.2f}")
                    print(k, f'{a}->{b}', f'{c}/{g}'.ljust(9), 'A:', pl(xa), '| B:', pl(xb),
                          f'| dF={fb-fa:+7.0f} vol={dvol:+7.0f} rate={drate:+7.0f}')
        print(k, f'{a}->{b}', 'TOTAL fill-attributed split: volume', round(tot_vol), 'rate', round(tot_rate))
