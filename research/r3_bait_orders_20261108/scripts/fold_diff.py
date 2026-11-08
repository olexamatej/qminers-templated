import pandas as pd, numpy as np
B='experiments/runs/20261108T012400900108Z-9fa33d1e01bb'; N='experiments/runs/20261108T012401110851Z-a078595b36de'
for f in range(1,6):
    a=pd.read_csv(f'{B}/folds/{f}/pnl.csv').set_index('timestamp_us').pnl
    b=pd.read_csv(f'{N}/folds/{f}/pnl.csv').set_index('timestamp_us').pnl
    d=(b-a).dropna(); s=d.diff().fillna(d.iloc[0]); s.index=(s.index/1e6).round(1)
    tot=d.iloc[-1]; top=s.reindex(s.abs().sort_values(ascending=False).index[:5])
    k3=s.abs().sort_values(ascending=False).index[:3]
    print(f'fold {f}: total delta {tot:+.0f}; top-3 seconds {s[k3].sum():+.0f}; rest {tot-s[k3].sum():+.0f}; '
          f'seconds changed {(s.abs()>0.5).sum()} of {len(s)}')
    print('   top:', ', '.join(f'{t:.0f}s {v:+.0f}' for t,v in top.items()))
