"""Passive-first execution of C003's actual take decisions (continuous train replay; train only).
For each C003 take order (diag kind 8; decision t = fill time - 5 ms), compare:
  IOC (actual): fill at the recorded price.
  Passive-first(T): at t+5 ms join the back of our-side touch queue (price b1 for a buy), queue ahead = touch qty
  at t+5 ms. Fill when cumulative market-taker volume hitting that price (sells at <= our price) exceeds the
  queue ahead (cancels ahead ignored -> conservative). If unfilled by t+5ms+T, cross at the then-touch (ask).
Value both at mid(t+H) per lot; quantity = actual take quantity. Split by C003 regime at decision and A/B."""
import numpy as np, pandas as pd, sys
sys.path.insert(0, "research/oracle_patterns_20261108")
from load import features
f = features(["timestamp_us", "bid", "ask", "mid", "bid_q", "ask_q"])
ts = f.timestamp_us.values.astype(np.int64); mid = f.mid.ffill().values
bid = f.bid.ffill().values; ask = f.ask.ffill().values; bq = f.bid_q.fillna(0).values; aq = f.ask_q.fillna(0).values
def at(t): return np.minimum(np.searchsorted(ts, t, side="right") - 1, len(ts) - 1)
st = np.load("logs/oracle_patterns/c003_state.npz")
d = pd.read_pickle("logs/oracle_patterns/c003_fills.pkl")
tk = d[d.kind == 8].groupby(["ts", "sign"]).agg(qty=("qty", "sum"), px=("price", lambda p: 0)).reset_index()
tk["vw"] = d[d.kind == 8].assign(n=lambda x: x.price * x.qty).groupby(["ts", "sign"]).n.sum().values / tk.qty.values
tk["t0"] = tk.ts - 5_000
tk["regime"] = st["regime"][at(tk.t0.values)]
tr = pd.read_csv("logs/oracle_patterns/noop_train/trades.csv")  # market-only taker flow
tt = tr.timestamp_us.values; tp = tr.price.values; tq = tr.quantity.values; tside = tr.taker_side.values
rows = []
for T in (50_000, 200_000, 1_000_000):
    for r in tk.itertuples():
        s = r.sign; t5 = r.t0 + 5_000
        i5 = at(t5)
        our = bid[i5] if s > 0 else ask[i5]
        ahead = bq[i5] if s > 0 else aq[i5]
        lo, hi = np.searchsorted(tt, [t5, t5 + T], side="right")
        # takers on the opposite side hitting our price or better-for-us
        m = (tside[lo:hi] == ("A" if s > 0 else "B")) & ((tp[lo:hi] <= our) if s > 0 else (tp[lo:hi] >= our))
        cum = np.cumsum(tq[lo:hi][m])
        filled = np.clip(cum[-1] - ahead, 0, r.qty) if len(cum) else 0.0
        iT = at(t5 + T)
        rest = r.qty - filled
        cross = ask[iT] if s > 0 else bid[iT]
        for H in (1_000_000, 5_000_000):
            mH = mid[at(r.t0 + H)]
            ioc = s * (mH - r.vw) * r.qty
            pf = s * (mH - our) * filled + s * (mH - cross) * rest
            rows.append(dict(T=T // 1000, H=H // 1000, regime=r.regime, per="A" if r.t0 < 1_350_000_000 else "B",
                             qty=r.qty, filled=filled, ioc=ioc, pf=pf))
x = pd.DataFrame(rows)
g = x.groupby(["T", "H", "regime", "per"]).agg(n=("qty", "size"), lots=("qty", "sum"), fill_share=("filled", "sum"),
                                               ioc=("ioc", "sum"), pf=("pf", "sum"))
g["fill_share"] = (g.fill_share / g.lots).round(3)
g["delta"] = g.pf - g.ioc
pd.set_option("display.width", 200)
print(g.round(0).to_string())
