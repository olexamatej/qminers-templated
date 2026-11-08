"""Seeded, causal FIFO synthetic tape generator, calibrated from a physical train prefix.

The limit placement law is the empirical distribution of side*(price-own_touch)
conditional on the pre-event spread, pooling sides. IOC placement is fitted
separately. Cancel times are scheduled at insertion, even if an order later fills.
Lifetimes are a SUM of independent exponentials (hypoexponential), not a mixture.
The default latent model combines diffusing quote centers with IOC-sign jumps,
calibrated from train-a event studies. Shifted-lognormal limit widths and narrow
normal IOC widths generate absolute prices; marketable limits are clipped back.
Marginal/ni modes retain failed memoryless kernels for model-risk comparisons.
Drift is an exogenous linear trend. These are inferred stress models, not a
verified account of the organisers' generator. Separate RNG streams preserve
common random prefixes across changes in rates, sizes and drift.

Example:
 python generator.py --profile r1 --seed 6101 --duration 2400 --out tapes/base.csv
 python generator.py --profile r1 --seed 6101 --duration 2400 --size-scale .5 --out tapes/small.csv
"""
import argparse
import hashlib
import heapq
import json
from pathlib import Path
import numpy as np
from market import Book,DT,book_stats
OUT=Path('/tmp/push1m/AC')

def generate(config,path,seed=6101,duration=2400.,rate_scale=1.,size_scale=1.,lifetime_scale=1.,
             ioc_scale=1.,limit_scale=1.,drift=0.,latent_pull=.25,record=True,placement_mode='latent',diffusion_scale=1.,width_mode='shifted',impact_mode='sqrt',impact_scale=1.):
    if duration<=0 or min(rate_scale,size_scale,lifetime_scale,ioc_scale,limit_scale)<=0:
        raise ValueError('duration and scale factors must be positive')
    rng=np.random.default_rng(seed)
    streams=[np.random.default_rng(z) for z in np.random.SeedSequence(seed).spawn(10)]
    gr=config['limit_rate']*rate_scale*limit_scale;fr=config['ioc_rate']*rate_scale*ioc_scale;rate=gr+fr
    n=int(rate*duration+12*np.sqrt(rate*duration)+100)
    times=np.cumsum(rng.exponential(1/rate,n));n=int(np.searchsorted(times,duration));times=times[:n]
    isg=streams[0].random(n)>=fr/rate;side=np.where(streams[1].random(n)<.5,1,-1)
    # Symmetric buy probability 1/2 avoids turning finite-sample sign noise into drift.
    normals=streams[2].standard_normal(n);gm,gs=config['G_size_lognormal'];fm,fs=config['F_size_lognormal']
    sizes=np.maximum(1,np.rint(np.exp(np.where(isg,gm,fm)+np.where(isg,gs,fs)*normals)*size_scale)).astype(np.int64)
    small,large=config['lifetime_exp_sum'];life=(streams[3].exponential(small,n)+streams[4].exponential(large,n))*lifetime_scale
    uu=streams[5].random(n)
    drift_u=streams[6].random(n)
    if placement_mode=='latent':
        lc=config['latent'];dts=np.diff(np.r_[0.,times])
        sigma=lc['diffusion_sigma'] if impact_mode=='independent' else lc.get('sqrt_residual_sigma',lc['diffusion_sigma']) if impact_mode=='sqrt' else lc.get('brownian_residual_sigma',lc['diffusion_sigma'])
        if impact_mode=='fixed':jumps=side*(~isg)*lc.get('ioc_impact',0.)*impact_scale
        elif impact_mode=='sqrt':jumps=side*(~isg)*lc.get('ioc_sqrt_impact',0.)*np.sqrt(np.minimum(sizes,1000))*impact_scale
        elif impact_mode=='independent':jumps=np.zeros(n)
        else:raise ValueError(impact_mode)
        phi=config['initial_mid']+np.cumsum(streams[7].standard_normal(n)*np.sqrt(dts)*sigma*diffusion_scale+jumps)+drift*times
        noises=streams[8].standard_normal(n)
        if width_mode=='shifted':
            gw=lc['G_shifted_lognormal'];fw=lc['F_deconvolved_normal'];shift=gw['shift']
        else:
            gw=lc['width_laws']['G']['lognormal'];fw=lc['width_laws']['F']['normal'];shift=0.
        widths=np.where(isg,shift+np.exp(gw['mu']+gw['sigma']*noises),fw['mu']+fw['sigma']*noises)
    placements={k:(np.asarray(v['distance']),np.cumsum(v['probability'])) for k,v in config['placement'].items()}
    for vals,probs in placements.values():probs[-1]=1.
    book=Book();pending=[];last_mid=float(config['initial_mid']);last_t=-1;rows=[];count=0
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    def stamp(t):
        nonlocal last_t
        # Strict microsecond ordering avoids ambiguous ties. Cancellation intent latency is <=1us affected.
        t=max(last_t+1,round(t*1e6));last_t=t;return t
    with path.open('w',buffering=1<<20) as f:
        f.write('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n')
        for j,t in enumerate(times):
            while pending and pending[0][0]<=t:
                ct,oid,ss,qq,pp,bt=heapq.heappop(pending)
                if not config.get('emit_dead_cancels',True) and oid not in book.orders:continue
                us=stamp(ct);book.remove(oid)
                f.write(f'{us/1e6:.6f},Cancel,{oid},,,,\n');count+=1
                if record:rows.append((us,-1,oid,ss,qq,pp,*book.state(),0,ct-bt))
            b,a=book.touch(1),book.touch(-1)
            if b and a:last_mid=(b+a)*.5
            # Empty-side reference keeps the last valid center, rather than zero-price insertion.
            if not b:b=int(np.floor(last_mid-.5))
            if not a:a=int(np.ceil(last_mid+.5))
            sp=max(1,a-b);s=int(side[j]);q=int(sizes[j]);g=bool(isg[j]);label='G' if g else 'F'
            key=label+str(min(sp,4))
            if key not in placements:key=label+str(max(int(k[1:]) for k in placements if k.startswith(label) and 'n' not in k))
            fitted_sp=int(key[1:])
            if placement_mode=='ni':
                bn=len(book.levels[1].get(book.touch(1),()))
                an=len(book.levels[-1].get(book.touch(-1),()))
                ni=s*(bn-an)/(bn+an+1e-9)
                z=min(9,max(0,int((ni+1)*5)))
                nk=key+'n'+str(z)
                if nk in placements:key=nk
            ds,cdf=placements[key];dist=int(ds[np.searchsorted(cdf,uu[j],side='right')])
            # For spreads absent from fitting, preserve distance behind the opposite touch for IOC,
            # and preserve signed midpoint placement for limits.
            dist+=int(round((sp-fitted_sp)*(.5 if g else 1.)))
            p=(b if s>0 else a)+s*dist
            if placement_mode=='latent':p=int(np.rint(phi[j]+s*(-widths[j] if g else widths[j])))
            if drift and placement_mode!='latent':
                latent=config['initial_mid']+drift*t
                attraction=float(np.clip(latent_pull*(latent-last_mid),-1.,1.))
                # Bernoulli rounding avoids a dead zone for sub-tick attraction.
                shift=(1 if attraction>0 else -1) if drift_u[j]<abs(attraction) else 0
                p+=shift
            if g:p=min(p,a-1) if s>0 else max(p,b+1)
            p=max(1,int(p));oid=1000001+j;us=stamp(t)
            tr=s*book.insert(oid,s,q,p,g)
            f.write(f'{us/1e6:.6f},Insert,{oid},{"B" if s>0 else "A"},{q},{p},{label}\n');count+=1
            if g:heapq.heappush(pending,(t+life[j],oid,s,q,p,t))
            if record:rows.append((us,1 if g else 2,oid,s,q,p,*book.state(),tr,0.))
        while pending and pending[0][0]<duration:
            ct,oid,s,q,p,bt=heapq.heappop(pending)
            if not config.get('emit_dead_cancels',True) and oid not in book.orders:continue
            us=stamp(ct);book.remove(oid)
            f.write(f'{us/1e6:.6f},Cancel,{oid},,,,\n');count+=1
            if record:rows.append((us,-1,oid,s,q,p,*book.state(),0,ct-bt))
    params=dict(seed=seed,duration=duration,rate_scale=rate_scale,size_scale=size_scale,lifetime_scale=lifetime_scale,ioc_scale=ioc_scale,limit_scale=limit_scale,drift=drift,latent_pull=latent_pull,placement_mode=placement_mode,diffusion_scale=diffusion_scale,width_mode=width_mode,impact_mode=impact_mode,impact_scale=impact_scale)
    receipt={'tape':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'rows':count,'params':params,
             'calibration':config,'generator_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    if record:
        events=np.asarray(rows,dtype=DT);receipt['book_stats']=book_stats(events,0,duration)
        np.save(path.with_suffix('.events.npy'),events)
    path.with_suffix('.json').write_text(json.dumps(receipt,indent=2))
    return receipt

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--calibration',default=str(OUT/'calibration_final.json'));ap.add_argument('--profile',default='r1');ap.add_argument('--out',required=True);ap.add_argument('--seed',type=int,default=6101);ap.add_argument('--duration',type=float,default=2400.)
    for key in ('rate-scale','size-scale','lifetime-scale','ioc-scale','limit-scale','latent-pull'):ap.add_argument('--'+key,type=float,default=.25 if key=='latent-pull' else 1.)
    ap.add_argument('--placement-mode',choices=['ni','marginal','latent'],default='latent');ap.add_argument('--width-mode',choices=['shifted','unshifted'],default='shifted');ap.add_argument('--impact-mode',choices=['fixed','sqrt','independent'],default='sqrt');ap.add_argument('--impact-scale',type=float,default=1.);ap.add_argument('--diffusion-scale',type=float,default=1.);ap.add_argument('--drift',type=float,default=0.);args=vars(ap.parse_args());config=json.loads(Path(args.pop('calibration')).read_text())[args.pop('profile')];path=args.pop('out')
    print(json.dumps(generate(config,path,**{k.replace('-','_'):v for k,v in args.items()}),indent=2),flush=True)
if __name__=='__main__':main()
