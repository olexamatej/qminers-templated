import numpy as np
from pathlib import Path
a = np.load(Path(__file__).with_name('calib.npy'))
t, mid, b, s, sp = a.T
q = b + s
# causal 10s realized vol as in strategy (on callback mids)
dm = np.diff(mid, prepend=mid[0]); d2 = dm * dm
cs = np.cumsum(d2); j = np.searchsorted(t, t - 10e6, side='right')
vol = np.sqrt((cs - np.concatenate([[0], cs])[j]) / 10.0)
gated = vol > 1.5
def fwd(h):
    k = np.searchsorted(t, t + h, side='left'); k = np.minimum(k, len(t) - 1)
    return mid[k] - mid
def fwd_gate(h):  # does the gate fire within (t, t+h]?
    g = np.cumsum(gated); k = np.minimum(np.searchsorted(t, t + h, side='right') - 1, len(t) - 1)
    return (g[k] - g) > 0
print('frac time-callbacks gated', gated.mean())
signed = b - s
for h in (0.5e6, 2e6, 5e6):
    f = fwd(h); fg = fwd_gate(h)
    base = ~gated
    print(f'h={h/1e6}s uncond(not gated): E|dm|={np.abs(f[base]).mean():.3f} P(gate fires)={fg[base].mean():.3f}')
    for thr in (300, 600, 1000, 2000):
        m = base & (q >= thr)
        if m.sum() < 10: continue
        sg = np.sign(signed[m])
        print(f'   q>={thr:5d} n={m.sum():5d} E|dm|={np.abs(f[m]).mean():.3f} E[sign*dm]={(sg*f[m]).mean():+.3f} P(gate fires)={fg[m].mean():.3f}')
    for k in (1, 2):
        m = base & (sp >= k)
        sg = np.sign(signed[m])
        print(f'   span>={k} n={m.sum():5d} E|dm|={np.abs(f[m]).mean():.3f} E[sign*dm]={(sg*f[m]).mean():+.3f} P(gate fires)={fg[m].mean():.3f}')
