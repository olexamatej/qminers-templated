from pathlib import Path
import json,csv,math,statistics,bisect,hashlib
D=Path('/tmp/r4-upside-calm-20261108')
def load(n):
 p=D/f'{n}-run';r=json.loads((p/'result.json').read_text()); rows=list(csv.DictReader((p/'pnl.csv').open()));return r,[(float(x['elapsed_s']),float(x['pnl'])) for x in rows]
br,bc=load('baseline');bt,bp=map(list,zip(*bc));out=[]
for n in ['baseline','closing','recovery','recovery100','recovery300','aligned_calibration']:
 if not (D/f'{n}-run/result.json').exists():continue
 r,c=load(n);t,p=map(list,zip(*c));assert t==bt;assert p[-1]==r['pnl'];assert abs(r['pnl']-(r['cash']+r['inventory']*r['mark_price']-r['breach_penalty']))<1e-7;assert abs(t[-1]-5999.993427)<1e-7,t[-1]
 diff=[a-b for a,b in zip(p,bp)];delta=diff[-1]
 def at(x):return diff[max(0,bisect.bisect_right(t,x)-1)]
 def blocks(step):
  edges=list(range(0,int(t[-1])+1,step))+[t[-1]]
  return [at(b)-at(a) for a,b in zip(edges,edges[1:])]
 stats={}
 for step in [30,60]:
  v=blocks(step);se=statistics.stdev(v)*math.sqrt(len(v));stats[str(step)]={'t':delta/se if se else 0.,'se':se,'largest_gain':max(v),'delta_without_best_block':delta-max(v),'delta_without_top3':delta-sum(sorted(v,reverse=True)[:3])}
 peak=p[0];dd=0
 for x in p:peak=max(peak,x);dd=max(dd,peak-x)
 seg=[at(t[-1]*(k+1)/5)-at(t[-1]*k/5) for k in range(5)]
 out.append({'name':n,'source_sha256':hashlib.sha256((D/f'{n}.py').read_bytes()).hexdigest(),'pnl':r['pnl'],'delta':delta,'delta_pct':100*delta/br['pnl'],'penalty':r['breach_penalty'],'delta_penalty':r['breach_penalty']-br['breach_penalty'],'sampled_dd':dd,'fills':r['fills'],'traded_volume':r['traded_volume'],'fifths_delta':seg,'paired':stats,'curve_points':len(c),'complete_end_s':t[-1]})
(D/'summary.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
