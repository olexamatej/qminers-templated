from pathlib import Path
import numpy as np,json
O=Path('/tmp/push1m/BB')
out={}
for f in sorted((O/'observations').glob('*.npz')):
 d=np.load(f);x=d['obs'];fills=d['fills'];t=x[:,0];mid=(x[:,1]+x[:,2])*.5;sp=x[:,2]-x[:,1];qi=x[:,8];pred=x[:,7]
 ix=np.searchsorted(t,t+1e6);ok=ix<len(t);ix=np.minimum(ix,len(t)-1);ok &= (t[ix]-t-1e6)<2e5;dm=mid[ix]-mid
 adj=np.where(sp==1,.096*qi+.296*qi**3,(.521*qi-.222*qi**3)*np.maximum(1,sp*.5));fair=mid+adj
 qb=np.minimum(x[:,2]-1,np.minimum(x[:,1]+1,np.floor(fair-.2)));qs=np.maximum(x[:,1]+1,np.maximum(x[:,2]-1,np.ceil(fair+.2)))
 rr={'cal_percentiles':np.percentile(x[:,12],[0,1,5,10,25,50,90,100]).tolist(),'expert_p50':float(np.median(x[:,13])),'all_slope':float(np.sum(pred[ok]*dm[ok])/np.sum(pred[ok]**2)),'states':{}}
 for side,p0,q0,touch in [(1,x[:,10],qb,x[:,1]),(-1,x[:,11],qs,x[:,2])]:
  signed=side*pred
  for name,m in [('back',side*(p0-touch)<0),('qonly',(side*(p0-touch)<0)&(q0==touch)),('touch',p0==touch),('favored',signed>.3)]:
   m &= ok&(sp==1)
   rr['states'][str(side)+name]={'n':int(m.sum()),'touch_markout':float(np.mean(side*(mid[ix[m]]-touch[m]))) if m.any() else None,'abs_pred':float(np.mean(abs(pred[m]))) if m.any() else None}
 if len(fills):
  fi=np.searchsorted(t,fills[:,0]+1e6);v=fi<len(t);fi=np.minimum(fi,len(t)-1);v &= t[fi]-fills[:,0]-1e6<2e5
  mo=fills[:,1]*(mid[fi]-fills[:,2]);q=fills[:,3]
  rr['fills']={'volume':int(q.sum()),'markout1s':float(np.average(mo[v],weights=q[v]))}
 out[f.stem]=rr
print(json.dumps(out,indent=2));(O/'results/diagnostic_analysis.json').write_text(json.dumps(out,indent=2))
