"""Second-by-second PnL difference of two continuous train replays (pnl.csv), largest windows and seconds."""
import sys, pandas as pd
a = pd.read_csv(sys.argv[1]).set_index('elapsed_s').pnl; b = pd.read_csv(sys.argv[2]).set_index('elapsed_s').pnl
d = (b - a).dropna(); w = d.groupby((d.index // 150) * 150).last(); g = w.diff().fillna(w)
print('B - A PnL change per 150 s window (|x| > 1500):'); print(g[g.abs() > 1500].round(0).to_string())
s = d.diff().dropna(); print('largest 1 s changes:'); print(s.reindex(s.abs().sort_values(ascending=False).index[:6]).round(0).to_string())
