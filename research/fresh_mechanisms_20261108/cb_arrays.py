"""Per-row (callback) arrays over train: t_us, best bid/ask, touch sizes, signed trade lots. Saved to
logs/fresh_cb.npz for offline diagnostics; aligned with logs/oracle_patterns/c003_state.npz rows."""
import sys
import numpy as np
sys.path.insert(0, 'research/fresh_mechanisms_20261108')
from book_replay import replay
T, B, A, BQ, AQ, TR, OP = [], [], [], [], [], [], []
for i, t, op, oid, s, v, p, life, fills, rem, b, pb, pa in replay('logs/oracle_patterns/train.csv', 3600.0):
    bb, ba = b.best(0), b.best(1)
    T.append(t); B.append(bb); A.append(ba)
    BQ.append(b.depth(0, bb) if bb else 0); AQ.append(b.depth(1, ba) if ba else 0)
    tr = sum(f[1] for f in fills) if fills else 0
    TR.append(tr if s == 0 else -tr)
    OP.append(0 if op == 'C' else (1 if life == 'G' else 2))
np.savez('logs/fresh_cb.npz', t=np.array(T), bid=np.array(B), ask=np.array(A), bq=np.array(BQ), aq=np.array(AQ),
         tr=np.array(TR), op=np.array(OP, dtype=np.int8))
print(len(T))
