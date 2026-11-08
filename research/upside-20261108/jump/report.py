from pathlib import Path
import csv,json,math,statistics,hashlib,bisect
P=Path('/tmp/r4-upside-jump-20261108')
def read(name):
 q=P/(name+'-run');r=json.loads((q/'result.json').read_text())
 with (q/'pnl.csv').open() as f:c=[(float(x['elapsed_s']),float(x['pnl'])) for x in csv.DictReader(f)]
 assert abs(c[-1][0]-5999.993427)<1e-6,c[-1]
 assert abs(c[-1][1]-r['pnl'])<1e-6
 assert abs(r['cash']+r['inventory']*r['mark_price']-r['breach_penalty']-r['pnl'])<1e-6
 peak=0;dd=0
 for _,y in c:peak=max(peak,y);dd=max(dd,peak-y)
 return r,c,dd
br,bc,bdd=read('baseline');rows=[]
for n in ['baseline','directional_depth','bounded_refill']:
 if not (P/(n+'-run/result.json')).exists():continue
 r,c,dd=read(n);assert [x[0] for x in c]==[x[0] for x in bc]
 ds=[x[1]-y[1] for x,y in zip(c,bc)];ts=[x[0] for x in c]
 def at(t):return ds[max(0,bisect.bisect_right(ts,t)-1)]
 blocks={}
 for size in [30,60,120]:
  ends=list(range(0,6000,size))+[ts[-1]]
  arr=[at(b)-at(a) for a,b in zip(ends,ends[1:])]
  arr=[0.0 if abs(x)<1e-6 else x for x in arr]
  se=statistics.stdev(arr)*math.sqrt(len(arr))
  ranked=sorted(zip(ends[:-1],arr),key=lambda x:x[1],reverse=True)
  blocks[str(size)]={'n':len(arr),'t':(sum(arr)/se if se else None),'sum':sum(arr),'se_total':se,'remove_best':sum(arr)-ranked[0][1],'remove_top3':sum(arr)-sum(x[1] for x in ranked[:3]),'positive':sum(x>0 for x in arr),'negative':sum(x<0 for x in arr),'top':ranked[:5],'worst':ranked[-5:]}
 row={'name':n,'source_sha256':hashlib.sha256((P/(n+'.py')).read_bytes()).hexdigest(),'metrics':r,'sampled_1s_drawdown':dd,'delta':r['pnl']-br['pnl'],'delta_percent':100*(r['pnl']/br['pnl']-1),'paired_blocks':blocks,'temporal_fifths':[at(b)-at(a) for a,b in zip([0,1200,2400,3600,4800],[1200,2400,3600,4800,ts[-1]])]}
 rows.append(row)
 print(n,'PnL',r['pnl'],'delta',row['delta'],'penalty',r['breach_penalty'],'DD',dd,'t60',blocks['60']['t'],'withoutBest',blocks['60']['remove_best'])
(P/'summary.json').write_text(json.dumps({'baseline_exact_parity':True,'full_train':True,'attribution':{'model':'gpt-6-astra','reasoning_effort':'high'},'results':rows,'limitations':['Entire public dataset is development TRAIN. Paired block statistics are descriptive after broad historical search, not independent significance.','Drawdown sampled at 1s can miss intrasecond excursions.','Scratch mechanism checks are outside repository CI.','Official R4 workspace uses Python simulator implementation, no _engine_native exists; unchanged evaluator preserves apples-to-apples comparison.']},indent=2))
