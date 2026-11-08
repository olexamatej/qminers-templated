"""Frozen five-fold prefix-only action-value screen; no policy PnL claims."""
from pathlib import Path
import json
import numpy as np
HERE=Path(__file__).resolve().parent

def fit(x,y):
    mu=x.mean(0);scale=x.std(0);scale[scale<1e-12]=1
    z=np.column_stack([np.ones(len(x)),(x-mu)/scale])
    penalty=np.eye(z.shape[1])*32;penalty[0,0]=0
    beta=np.linalg.solve(z.T@z+penalty,z.T@y)
    return mu,scale,beta

def block_stats(times,deltas,folds):
    errors={};total=float(np.sum(deltas));primary=[]
    for seconds in (30,60,150):
        vals=[]
        for fold in range(1,6):
            mask=folds==fold;t=times[mask];d=deltas[mask];lo=(1350+(fold-1)*450)*1000000
            count=450//seconds
            b=np.minimum(((t-lo)//(seconds*1000000)).astype(int),count-1)
            per=np.bincount(b,weights=d,minlength=count);vals.extend(per.tolist())
        a=np.array(vals);se=float(a.std(ddof=1)*np.sqrt(len(a)))
        errors[str(seconds)]=se
        if seconds==30:primary=vals
    se=max(errors.values());largest=sorted(primary,key=abs,reverse=True)[:3]
    return dict(delta=total,se=se,t=total/se if se else None,ci95=[total-1.96*se,total+1.96*se],se_by_seconds=errors,delta_without_top3_abs=total-sum(largest),blocks_30s=primary)

def main():
    a=np.load(HERE/'dataset.npz')['rows'];x=a[:,2:8];v=a[:,8:10];times=a[:,0].astype('int64')
    y=np.column_stack([v[:,0],v[:,1]-v[:,0]])
    results=[];oos=[]
    for k,start in enumerate(range(1350,3600,450),1):
        lo=start*1000000;hi=(start+450)*1000000
        train=times+1000000<lo;test=(times>=lo)&(times+1000000<hi)
        mu,scale,beta=fit(x[train],y[train]);z=np.column_stack([np.ones(test.sum()),(x[test]-mu)/scale]);pred=z@beta
        estimates=np.column_stack([np.zeros(len(pred)),pred[:,0],pred[:,0]+pred[:,1]])
        chosen=np.argmax(estimates,axis=1);reverse=np.where(chosen==1,2,np.where(chosen==2,1,0))
        actions=np.column_stack([np.zeros(test.sum()),v[test]])
        constant=int(np.argmax(np.r_[0,v[train].mean(0)]))
        realized=actions[np.arange(len(pred)),chosen];base=actions[:,constant];rev=actions[np.arange(len(pred)),reverse]
        mse=float(np.mean((pred[:,1]-y[test,1])**2));prior=float(np.mean((y[train,1].mean()-y[test,1])**2))
        row=dict(fold=k,train_rows=int(train.sum()),test_rows=int(test.sum()),last_train_label_us=int(np.max(times[train]+1000000)),test_interval=[lo,hi],mu=mu.tolist(),scale=scale.tolist(),beta=beta.tolist(),prefix_constant=constant,selected=float(realized.sum()),constant=float(base.sum()),reversed=float(rev.sum()),delta=float((realized-base).sum()),difference_mse=mse,prior_difference_mse=prior,choices=np.bincount(chosen,minlength=3).tolist())
        results.append(row)
        oos.append(np.column_stack([times[test],np.full(test.sum(),k),pred,chosen,reverse,realized,base,rev,y[test,1]]))
    oos=np.concatenate(oos);np.savez_compressed(HERE/'oos.npz',rows=oos)
    stats=block_stats(oos[:,0],oos[:,6]-oos[:,7],oos[:,1]);revstats=block_stats(oos[:,0],oos[:,6]-oos[:,8],oos[:,1])
    mse=sum(r['difference_mse']*r['test_rows'] for r in results)/len(oos);prior=sum(r['prior_difference_mse']*r['test_rows'] for r in results)/len(oos)
    passed=stats['delta']>0 and (stats['t'] or 0)>=2 and sum(r['delta']>0 for r in results)>=3 and mse<prior
    summary=dict(status='completed',scope='train-only-label-proxy',gate_pass=passed,folds=results,paired_vs_prefix_constant=stats,paired_vs_reversed=revstats,difference_mse=mse,prior_difference_mse=prior,oos_rows=len(oos),oos_columns=['decision_us','fold','pred_touch','pred_improve_minus_touch','choice','reverse_choice','selected_value','constant_value','reversed_value','actual_improve_minus_touch'],actions=['Wait','Touch','Improve'],decision='implement economic suite' if passed else 'stop at predictive gate; no economic claims or parameter expansion')
    (HERE/'screen.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({k:v for k,v in summary.items() if k not in ('folds','oos_columns')},indent=2))
if __name__=='__main__':main()
