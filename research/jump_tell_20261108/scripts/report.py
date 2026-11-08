import json, sys
J=json.load(open(sys.argv[1]))
print(f"{'t0':>9} {'dir':>3} {'move':>6} {'settle-m0':>9} | {'oracle snipe (best tau)':>28} | {'first visible signal':>22} | value then | prepos 1000 lots")
for j in J:
    rows=j['rows']; up=j['up']; m0=j['m0']
    best=max(rows,key=lambda r:r[2])
    # first visible signal: visible best on the jump-direction side crosses old touch by >=5 ticks
    # up: best bid >= old_ask+5 OR best ask >= old_ask+5 ; down: mirrored
    old=[r for r in rows if r[0]<=j['t0']][-1] if any(r[0]<=j['t0'] for r in rows) else rows[0]
    ob,oa=old[3],old[4]
    sig=None
    for r in rows:
        if r[0]<=j['t0']: continue
        b,a=r[3],r[4]
        if up and ((a is None) or a>=oa+5 or (b is not None and b>=oa+3)): sig=r;break
        if (not up) and ((b is None) or b<=ob-5 or (a is not None and a<=ob-3)): sig=r;break
    pp=1000*abs(j['settle']-m0)
    s=f"{sig[0]-j['t0']:+.3f}s lots {sig[1]:4d} val {sig[2]/1e3:6.1f}k" if sig else 'none'
    print(f"{j['t0']:9.3f} {'UP' if up else 'DN':>3} {j['move']:+6.1f} {j['settle']-m0:+9.1f} | tau {best[0]-j['t0']:+.3f}s lots {best[1]:4d} val {best[2]/1e3:6.1f}k | {s} | {pp/1e3:6.1f}k")
