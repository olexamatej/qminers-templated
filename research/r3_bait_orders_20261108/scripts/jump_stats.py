"""Stats over the jump table from jumps.py (continuous train replays): positioning vs pre-jump passive activity."""
import sys, pandas as pd
from scipy.stats import fisher_exact, binomtest
j = pd.read_csv(sys.argv[1])
calm = j.pasA_vol3s == 0; heavy = j.pasA_vol3s >= 300
for name, m in (('calm (no C003 passive fills in 3 s before)', calm), ('heavy (>=300 C003 passive lots in 3 s before)', heavy), ('other', ~calm & ~heavy)):
    x = j[m]; print(f'{name}: n={len(x)}  C003 with/against {int((x.withA > 0).sum())}/{int((x.withA < 0).sum())}   noimp with/against {int((x.withB > 0).sum())}/{int((x.withB < 0).sum())}')
t = [[int((j[calm].withA > 0).sum()), int((j[calm].withA < 0).sum())], [int((j[heavy].withA > 0).sum()), int((j[heavy].withA < 0).sum())]]
print('Fisher exact, C003 with/against, calm vs heavy:', t, 'p=%.4f' % fisher_exact(t)[1])
dif = j[j.invA != j.invB]; w = int((dif.est_dPnL > 0).sum())
print(f'jumps where the two positions differ: {len(dif)}; noimp better {w}, C003 better {len(dif) - w}; sign test p={binomtest(w, len(dif)).pvalue:.2f}')
print('position-based delta (noimp - C003): all %+.0f, without the 2617 s jump %+.0f' % (dif.est_dPnL.sum(), dif[dif.onset.round() != 2617].est_dPnL.sum()))
