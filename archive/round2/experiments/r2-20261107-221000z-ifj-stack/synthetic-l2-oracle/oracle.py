"""Exact DP in the explicitly defined sampled L2 taker model; not an IFJ backtest."""
import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.ndimage import maximum_filter1d


def curve(levels,limit):
    out=np.full(limit+1,np.nan);out[0]=0.;n=0;total=0.
    for price,vol in levels:
        count=min(int(vol),limit-n)
        if count>0:out[n+1:n+count+1]=total+price*np.arange(1,count+1);n+=count;total=out[n]
        if n==limit:break
    return out


def cash_curve(bids,asks,cap):
    k=2*cap;out=np.full(2*k+1,-np.inf);out[k]=0
    b,a=curve(bids,k),curve(asks,k)
    out[:k]=b[1:][::-1];out[k+1:]=-a[1:]
    return np.where(np.isnan(out),-np.inf,out)


def backward_max(z,width):
    return maximum_filter1d(z,size=width,origin=(width-1)//2,mode='constant',cval=-np.inf)


def transition(prev,q,bids,asks):
    n=len(q);best=prev.copy()
    for buy,levels in [(True,asks),(False,bids)]:
        volume=0;value=0.
        for price,qty in levels:
            lo=volume+1;hi=min(n-1,volume+int(qty))
            if lo>n-1:break
            if hi>=lo:
                z=prev+price*q
                offset=value-price*volume
                if buy:
                    vals=backward_max(z,hi-lo+1)[:n-lo]-price*q[lo:]-offset
                    best[lo:]=np.maximum(best[lo:],vals)
                else:
                    vals=backward_max(z[::-1],hi-lo+1)[n-1-lo::-1]-price*q[:n-lo]+offset
                    best[:n-lo]=np.maximum(best[:n-lo],vals)
            volume+=int(qty);value+=price*int(qty)
    return best


def solve(times,books,cap,free_band=100,penalty_rate=10000):
    q=np.arange(-cap,cap+1,dtype=float);n=len(q);prev=np.full(n,-np.inf);prev[cap]=0;history=[prev.copy()]
    costs=[];penalties=[]
    for i,(bids,asks) in enumerate(books):
        dt=times[i+1]-times[i] if i+1<len(times) else 0
        pen=np.where(abs(q)>free_band,penalty_rate*dt,0)
        prev=transition(prev,q,bids,asks)-pen;history.append(prev.copy());costs.append(cash_curve(bids,asks,cap));penalties.append(pen)
    terminal=costs[-1][2*cap-q.astype(int)]
    last=int(np.argmax(prev+terminal));opt=float((prev+terminal)[last]);terminal_cash=float(terminal[last]);path=[]
    cash=terminal_cash;penalty=0;lots=abs(int(q[last]));max_abs=0
    for i in range(len(books)-1,-1,-1):
        cand=history[i]+costs[i][last-np.arange(n)+2*cap]-penalties[i][last]
        before=int(np.argmax(cand));assert np.isclose(cand[before],history[i+1][last],atol=1e-6)
        delta=int(q[last]-q[before]);cf=float(costs[i][delta+2*cap]);pp=float(penalties[i][last])
        cash+=cf;penalty+=pp;lots+=abs(delta);max_abs=max(max_abs,abs(int(q[last])))
        path.append({'step':i,'target':int(q[last]),'delta':delta,'cash_relative':cf,'holding_penalty':pp})
        last=before
    assert last==cap and np.isclose(cash-penalty,opt,atol=1e-6) and opt>=-1e-6
    return {'pnl':opt,'cash_relative':cash,'penalty':penalty,'lots_including_terminal_sweep':lots,'max_abs_inventory':max_abs,'path':path[::-1]}


def test():
    rng=np.random.default_rng(6703)
    for cap in range(1,7):
        q=np.arange(-cap,cap+1,dtype=float)
        for _ in range(30):
            bids=[(-1-i,int(rng.integers(0,6))) for i in range(4)];asks=[(1+i,int(rng.integers(0,6))) for i in range(4)]
            prev=rng.normal(size=len(q));prev[rng.random(len(q))<.2]=-np.inf
            c=cash_curve(bids,asks,cap);expected=np.array([max(prev[k]+c[j-k+2*cap] for k in range(len(q))) for j in range(len(q))])
            np.testing.assert_allclose(transition(prev,q,bids,asks),expected,rtol=0,atol=1e-10)
    # Known profitable move: buy at101, sell at109 =>8 per lot; no outside-band holding.
    result=solve(np.array([0.,1.]),[([(99.,100)],[(101.,100)]), ([(109.,100)],[(111.,100)])],3,free_band=3)
    assert result['pnl']==24 and result['penalty']==0
    return {'randomized_direct_enumeration_cases':180,'known_two_book_profit':24,'recovered_schedules_reconciled':True}


def main():
    p=argparse.ArgumentParser();p.add_argument('data');p.add_argument('--out',required=True);a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    checks=test();data=Path(a.data);d=pd.read_csv(data);rows=[];start=time.monotonic()
    for episode,g in d.groupby('episode_id',sort=False):
        times=g.relative_time_s.to_numpy(float);assert np.all(np.diff(times)>0)
        ref=float(g.mid.iloc[0]);books=[]
        for _,r in g.iterrows():
            bids=[(float(r.best_bid)-i-ref,int(r[f'bid_vol_{i}'])) for i in range(20) if r[f'bid_vol_{i}']>0]
            asks=[(float(r.best_ask)+i-ref,int(r[f'ask_vol_{i}'])) for i in range(20) if r[f'ask_vol_{i}']>0]
            assert bids and asks and bids[0][0]<asks[0][0];books.append((bids,asks))
        one={'episode':str(episode),'rows':len(g),'duration_s':float(times[-1]-times[0]),'reference_mid':ref}
        for cap in [100,1000]:one[str(cap)]=solve(times,books,cap)
        rows.append(one)
        if len(rows)%50==0:print('episodes',len(rows),flush=True)
    result={'input_sha256':hashlib.sha256(data.read_bytes()).hexdigest(),'input_rows':len(d),'episodes':len(rows),'duration_sum_s':sum(r['duration_s'] for r in rows),'model':'snapshot-only perfect-foresight taker DP; conditional benchmark, not original event simulator maximum','checks':checks,'totals':{str(cap):{k:sum(r[str(cap)][k] for r in rows) for k in ['pnl','cash_relative','penalty','lots_including_terminal_sweep']} for cap in [100,1000]},'runtime_s':time.monotonic()-start,'attribution':{'member':'olexamatej','model':'gpt-6.1-sol','reasoning_effort':'medium'}}
    (out/'oracle-results.json').write_text(json.dumps(result,indent=2)+'\n');(out/'episode-schedules.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
