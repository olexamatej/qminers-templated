import json, numpy as np
d=json.load(open('/home/lufy/hackathons/qminers/qminers-templated/data/round2_pnl.json'))
print('teams',len(d))
for t in d[:12]:
    s=t['pnlSeries']; print(f"{t['rank']:3d} {t['teamName'][:28]:28s} pnl {t['pnl']:12.0f}  pts {len(s)} last t {s[-1]['elapsedS']} last pnl {s[-1]['pnl']}")
print('...'); 
for t in d[12:]:
    print(f"{t['rank']:3d} {t['teamName'][:28]:28s} {t['pnl']:12.0f}", end=' |')
print()
