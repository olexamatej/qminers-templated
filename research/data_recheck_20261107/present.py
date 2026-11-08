"""Generate comparison figures and one offline HTML file from recheck outputs."""
import csv
import hashlib
import json
import math
import re
from pathlib import Path
BASE=Path(__file__).resolve().parent
OLD=BASE.parent/'sample_audit_20261107'
s=json.loads((BASE/'results/summary.json').read_text());old=json.loads((OLD/'results/00_sample/summary.json').read_text());plan=json.loads((BASE/'frozen_plan.json').read_text())
with (BASE/'results/grid_1s.csv').open() as f:rows=list(csv.DictReader(f))
prices=[[(float(r['t_s'])*1e6-s['metadata']['first_us'])/6e7,float(r['mid']) if math.isfinite(float(r['mid'])) else None] for r in rows]
style=re.search(r'<style>(.*?)</style>',(OLD/'overview.template.html').read_text(),re.S).group(1)
style+='\n@media(max-width:560px){.table-wrap th:last-child,.table-wrap td:last-child{display:table-cell}.table-wrap tbody td:first-child{min-width:110px}}\n'
data=dict(summary=s,old=old,plan=plan,prices=prices)
html=(BASE/'overview.template.html').read_text().replace('__STYLE__',style).replace('__AUDIT_DATA__',json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':')).replace('</','<\\/'))
(BASE/'overview.html').write_text(html)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.hashsalt':'qminers-recheck-20261107'})
fig,ax=plt.subplots(2,1,figsize=(10,7),layout='constrained')
x=np.array([p[0] for p in prices]);y=np.array([p[1] if p[1] is not None else np.nan for p in prices])
ax[0].plot(x,y,lw=1,color='#365db6');ax[0].set(xlabel='Elapsed minutes',ylabel='Midpoint [ticks]',title='Replacement dataset — provenance/round unconfirmed')
for t in plan['boundaries_us'][1:3]:ax[0].axvline((t-s['metadata']['first_us'])/6e7,color='gray',ls='--',lw=.8)
ax[1].plot(x,[float(r['spread']) for r in rows],lw=.6,color='#28755e');ax[1].set(xlabel='Elapsed minutes',ylabel='Spread [ticks]')
def save(fig,name):
 fig.savefig(BASE/f'{name}.png',dpi=160,bbox_inches='tight')
 p=BASE/f'{name}.svg';fig.savefig(p,bbox_inches='tight',metadata={'Date':None});p.write_text('\n'.join(l.rstrip() for l in p.read_text().splitlines())+'\n');plt.close(fig)
save(fig,'new_market')
fig,ax=plt.subplots(1,2,figsize=(11,4),layout='constrained')
for data,label,color in [(old,'Original starter','#365db6'),(s,'Replacement','#b03d4d')]:
 e=data['event_study_signed_mid_change'];ax[0].plot([r['lag_s'] for r in e],[r['mean'] for r in e],'o-',label=label,color=color)
ax[0].set(xlabel='Seconds from aggressive insert',ylabel='Signed midpoint change [ticks]',title='One observation per aggressive insert');ax[0].legend();ax[0].axhline(0,color='gray',lw=.8)
p=[p for p in s['probes'] if p['direction']==1 and p['latency_ms']==5]
ax[1].bar([p['split'] for p in p],[p['average_roundtrip'] for p in p],color='#b03d4d');ax[1].axhline(0,color='gray',lw=.8);ax[1].set(ylabel='PnL / roundtrip [tick × lot]',title='Same fixed probe — replacement dataset')
save(fig,'edge_comparison')
print(f'Created HTML and comparison figures: {BASE}')
