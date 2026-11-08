"""Leave-one-round-out HB25 fits for C003's 25-feature forecast.

uv run python research/xround_fit_20261108/scripts/fit.py prepare     # market-only feature caches (R1, R2 full; R3 train)
uv run python research/xround_fit_20261108/scripts/fit.py fit         # OLS fits per recipe -> fits.json + strategy files

Same features, label (1.005 s mid move) and OLS convention as experiment_tools/hb25.py (per-round demeaned target,
intercept). R1 uses its historical train [0, 4740 s) for the `r1` recipe (reproduces C003's COEF), every pooled recipe uses
all rows of R1/R2 and R3 train [0, 3600 s). Each strategy file is C003 with only COEF/INTERCEPT replaced.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

from experiment_tools import hb25

ROOT = Path('research/xround_fit_20261108')
CACHE = Path('/private/tmp/claude-501/-Users-Matyas-Krejza-Documents-hackathons-qminers-templated/'
             '6a79cda9-ef4a-491c-9847-a597c6698a52/scratchpad/xfit')
TAPES = {'r1': ('data/archive/round1_ARCHIVED_DO_NOT_USE.csv', 10**13),
         'r2': ('data/archive/round2_ARCHIVED_DO_NOT_USE.csv', 10**13),
         'r3': ('data/round3.csv', 3_600_000_000)}
R1_TRAIN_END = 4_740_000_000
RECIPES = {'r1': ['r1'], 'r2': ['r2'], 'r3': ['r3'], 'r12': ['r1', 'r2'], 'r13': ['r1', 'r3'], 'r23': ['r2', 'r3'],
           'r123': ['r1', 'r2', 'r3']}


def rows(tape, train_only):
    c = CACHE / tape
    z = np.load(c / 'labels.npz')
    m = z['label_available'] & (z['information_start'] >= z['ts'][0])
    if train_only:
        m &= z['information_end'] < R1_TRAIN_END
    x = np.load(c / 'features.npy', mmap_mode='r')
    y = z['y'][m]
    return np.asarray(x[m]), y - y.mean()


def main(cmd):
    if cmd == 'prepare':
        for k, (src, end) in TAPES.items():
            hb25.prepare(Path(src), CACHE / k, end)
            print(k, 'ok')
        return
    src = Path('strategies/hybrid_mm_r3_regime_fv.py').read_text()
    out = {}
    for name, tapes in RECIPES.items():
        parts = [rows(t, train_only=(name == 'r1')) for t in tapes]
        x = np.concatenate([p[0] for p in parts])
        y = np.concatenate([p[1] for p in parts])
        beta = np.linalg.lstsq(x, y, rcond=None)[0]
        out[name] = {'intercept': float(beta[0]), 'coef': beta[1:].tolist(), 'rows': int(len(y))}
        s, n1 = re.subn(r'    COEF = \([^)]*\)', '    COEF = (' + ', '.join(repr(float(c)) for c in beta[1:]) + ')', src, count=1)
        s, n2 = re.subn(r'    INTERCEPT = [-0-9.e]+', f'    INTERCEPT = {float(beta[0])!r}', s, count=1)
        assert n1 == n2 == 1
        (ROOT / f'c003_{name}.py').write_text(s)
        print(name, len(y), 'coef[:5]', np.round(beta[1:6], 4))
    (ROOT / 'fits.json').write_text(json.dumps(out, indent=1))


if __name__ == '__main__':
    main(sys.argv[1])
