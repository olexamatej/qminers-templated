import sys, json
sys.path.insert(0,'experiments/r1-20261107-135000z-hybrid-mm/research')
from cv_eval import cv_jobs, summarize, run_many, R
base={'EDGE':0.15,'EDGE2':0.5,'FAIR_K':0.4,'EDGE_INC':0.2,'EDGE_RED':0.1,'FAIR_K3':0.4}
v3=[json.load(open(R/'cv'/f'v3_coef_cv_f{k}.json')) for k in range(5)]
def v(js):
    for k,j in enumerate(js): j['params'].update(COEF=v3[k]['coef'],INTERCEPT=v3[k]['intercept'])
    return js
jobs=v(cv_jobs('HB3',base))
for ext,tmax,vol in [(100,10_000,150),(100,30_000,150),(300,10_000,150),(300,30_000,150),(100,10_000,50),(900,10_000,300)]:
    jobs+=v(cv_jobs(f'burst ext{ext} wait{tmax//1000}ms vol{vol}',dict(base,BAND_EXT=ext,BREACH_MAX_US=tmax,BURST_VOL=vol)))
rs=run_many(jobs,9)
with open('logs/hmm/burst.jsonl','w') as fh: summarize(rs,'HB3',fh)
for tag in sorted({r['tag'] for r in rs}):
    bq=sum(r.get('stats',{}).get('burst_quotes',0) for r in rs if r['tag']==tag)
    print(f'{tag:<36} burst-quote events={bq} volume={sum(r.get("traded_volume",0) for r in rs if r["tag"]==tag)}')
