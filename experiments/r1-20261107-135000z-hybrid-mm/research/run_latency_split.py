import sys, json
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,'experiments/r1-20261107-135000z-hybrid-mm/research')
from latency_split import run_split
from cv_eval import cv_jobs, summarize, R
base={'EDGE':0.15,'EDGE2':0.5,'FAIR_K':0.4,'EDGE_INC':0.2,'EDGE_RED':0.1,'FAIR_K3':0.4}
v3=[json.load(open(R/'cv'/f'v3_coef_cv_f{k}.json')) for k in range(5)]
jobs=[]
for o,c in [(5,5),(5,0),(0,5),(0,0)]:
    js=cv_jobs(f'orders {o}ms / cancels {c}ms',base)
    for k,j in enumerate(js): j['params'].update(COEF=v3[k]['coef'],INTERCEPT=v3[k]['intercept']); j['ord_ms']=o; j['can_ms']=c
    jobs+=js
with ProcessPoolExecutor(10) as ex: rs=list(ex.map(run_split,jobs))
print('engine', rs[0]['engine'])
with open('logs/hmm/lat_split.jsonl','w') as fh: summarize(rs,'orders 5ms / cancels 5ms',fh)
for tag in sorted({r['tag'] for r in rs}):
    v=sum(r['traded_volume'] for r in rs if r['tag']==tag); st=sum(r['stats']['stale_fill_vol'] for r in rs if r['tag']==tag)
    print(f'{tag:<28} volume={v} fills-after-cancel-sent={st}')
