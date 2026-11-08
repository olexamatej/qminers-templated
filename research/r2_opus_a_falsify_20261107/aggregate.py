"""Aggregate opus-A refit window controls vs TSL0/VOL21 refit WF receipts."""
import json, sys
import numpy as np
L = sys.argv[1]; runs = L + '/experiments/runs/'
fold = lambda rid: np.array([json.load(open(f'{runs}{rid}/folds/{k}/outcome.json'))['metrics']['pnl'] for k in range(1, 6)])
T = fold('20261107T200419379116Z-856547763c07'); V = fold('20261107T200914766696Z-cacbe697918a'); R20 = fold('20261107T201938388318Z-a4d861aef464')
r = json.load(open(sys.argv[2])); P = np.zeros((5, 5))
for x in r: P[x['seed'] - 1, x['fold'] - 1] = x['pnl']
I = np.array([x['pnl'] for x in json.load(open(sys.argv[3]))]); Vw = np.array([x['pnl'] for x in json.load(open(sys.argv[4]))])
D = P - T
out = dict(TSL0=T.tolist(), TSL0_sum=T.sum(), VOL21=V.tolist(), VOL21_sum=V.sum(), VOL21_window_replay_parity=bool(np.allclose(Vw, V)),
           RAND20_1s_lead=R20.tolist(), RAND20_sum=R20.sum(), VOL_minus_TSL0=(V - T).round(2).tolist(),
           rset_sums=P.sum(1).round(2).tolist(), rset_mean_sum=P.sum(1).mean(), rset_delta_fold_mean=D.mean(0).round(0).tolist(),
           rset_delta_fold_min=D.min(0).round(0).tolist(), rset_delta_fold_max=D.max(0).round(0).tolist(),
           ratio_mean_rset_delta_to_vol_delta=D.sum(1).mean() / (V - T).sum(), ratio_per_seed=(D.sum(1) / (V - T).sum()).round(3).tolist(),
           vol_beats_every_seed_total=bool((V.sum() > P.sum(1)).all()), vol_beats_max_seed_per_fold=(V > P.max(0)).tolist(),
           INV=I.tolist(), INV_sum=I.sum(), INV_minus_TSL0=(I - T).round(0).tolist(), VOL_minus_INV=(V - I).round(0).tolist())
print(json.dumps(out, indent=1, default=float))
