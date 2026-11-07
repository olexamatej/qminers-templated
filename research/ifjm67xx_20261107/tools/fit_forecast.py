"""OLS IFJ forecast: explicit complete execution-aligned labels and immutable fit receipts."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np

def fit(record, end_us, latency_us=5000, horizon_us=500000):
    z=np.load(record);rows=z['rec'];mids=z['mid'];names=z['names'][5:].tolist()
    t=rows[:,0];X=rows[:,5:];mt,mv=mids[:,0],mids[:,1]
    def at(q): return mv[np.clip(np.searchsorted(mt,q,side='right')-1,0,len(mv)-1)]
    stop=t+latency_us+horizon_us
    y=at(stop)-at(t+latency_us)
    # All feature EMA history starts at tape start (67us); only complete forward labels included.
    mask=(t>=60000000)&(stop<end_us)&(stop<=mt[-1])
    A=np.column_stack([X,np.ones(len(t))]);coef=np.linalg.lstsq(A[mask],y[mask],rcond=1e-8)[0]
    pred=A@coef
    metrics={}
    for name,mask2 in [('fit',mask),('wf',(t>=1350000000)&(stop<3600000000)),('late',(t>=3600000000)&(stop<mt[-1]))]:
        metrics[name]={'n':int(mask2.sum()),'corr':float(np.corrcoef(y[mask2],pred[mask2])[0,1]),'mse':float(np.mean((y[mask2]-pred[mask2])**2))}
    return {'recipe':'ifj15-execution-aligned-ols-v1','record_sha256':hashlib.sha256(Path(record).read_bytes()).hexdigest(),
            'dataset':'88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4','features':names,
            'information_start_us':67,'sample_start_us':60000000,'fit_end_exclusive_us':int(end_us),
            'label':'mid(t+505000us)-mid(t+5000us)','latency_us':latency_us,'horizon_us':horizon_us,
            'last_actual_label_us':int(stop[mask][-1]),'samples':int(mask.sum()),'coef':coef[:-1].tolist(),'intercept':float(coef[-1]),
            'metrics':metrics,'exposure':'full-tape fit is in-sample; prefix fit precedes score windows'}

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('record');a.add_argument('out');p=a.parse_args()
    out=Path(p.out);out.mkdir(parents=True,exist_ok=True)
    for name,end in [('prefix',1350000000),('full',5999996014)]:
        r=fit(p.record,end);(out/f'{name}.json').write_text(json.dumps(r,indent=2)+'\n')
        print(name,r['samples'],r['last_actual_label_us'],r['metrics'])
