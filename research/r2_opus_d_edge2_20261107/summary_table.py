import json, sys
res = json.load(open(sys.argv[1]))
F = [str(k) for k in range(1,6)]
print(f'{"var":8s} {"pnl":>7s} {"dPnL":>7s} | pas.lots s1   s2    s3p | s>=2 pas: lots  edge0  jump  mo1s  mo5s mo30s | take lots | dEdgeFill dInvMTM')
for v in res:
    tot = {}
    for k in F:
        for b, e in res[v][k]['buckets'].items():
            sc, kc = b.split('|')
            for c in ('lots','edge0','jump','mo_1000ms','mo_5000ms','mo_30000ms'):
                tot[(sc, kc, c)] = tot.get((sc, kc, c), 0) + e[c]
    Pp = lambda sc, c: sum(tot.get((sc, kc, c), 0) for kc in ('improve','touch','behind'))
    W = lambda c: Pp('s2', c) + Pp('s3p', c)
    pnl = sum(res[v][k]['pnl'] for k in F); p0 = sum(res['tsl0'][k]['pnl'] for k in F)
    de = sum(res[v][k]['decomp']['edge_at_fill_vs_mid'] - res['tsl0'][k]['decomp']['edge_at_fill_vs_mid'] for k in F)
    di = sum(res[v][k]['decomp']['inventory_mtm'] - res['tsl0'][k]['decomp']['inventory_mtm'] for k in F)
    tl = sum(tot.get((sc,'take','lots'),0) for sc in ('s1','s2','s3p'))
    print(f'{v:8s} {pnl:7.0f} {pnl-p0:7.0f} | {Pp("s1","lots"):7.0f} {Pp("s2","lots"):6.0f} {Pp("s3p","lots"):6.0f} | {W("lots"):6.0f} {W("edge0"):6.0f} {W("jump"):6.0f} {W("mo_1000ms"):6.0f} {W("mo_5000ms"):6.0f} {W("mo_30000ms"):6.0f} | {tl:7.0f} | {de:7.0f} {di:7.0f}')
