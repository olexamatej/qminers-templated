"""Refit-protocol diagnostic window replay: L's replay_logs.main with the fold's hb25-ols-v1 COEF/INTERCEPT injected.

usage: refit_replay.py <strategy.py> <fold> <out_dir> [fit_run_id] [KEY=VALUE ...]
Coefficients come from experiments/runs/<fit_run_id>/folds/<fold>/fit.json (fit on the expanding train prefix only).
Optional KEY=VALUE overrides set extra class attributes (diagnostic variants), parsed as Python literals.
"""
import ast, json, sys
from pathlib import Path
sys.path.insert(0, 'research/r2_information_first_20261107')
import instrument, replay_logs  # noqa: E402
from simulator import main as smain  # noqa: E402

FIT_RUN = '20261107T200419379116Z-856547763c07'


def patched_loader(coef, intercept, extra):
    orig = smain.load_strategy_from_file

    def load(path, **kw):
        s = orig(path, **kw)
        cls = type(s)
        cls.COEF = tuple(coef)
        cls.INTERCEPT = float(intercept)
        for k, v in extra.items():
            assert hasattr(cls, k), k
            setattr(cls, k, v)
        return s
    return load


if __name__ == '__main__':
    path, fold, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    rest = sys.argv[4:]
    run = rest.pop(0) if rest and '=' not in rest[0] else FIT_RUN
    extra = {k: ast.literal_eval(v) for k, v in (a.split('=', 1) for a in rest)}
    fit = json.loads(Path(f'experiments/runs/{run}/folds/{fold}/fit.json').read_text())
    ld = patched_loader(fit['coef'], fit['intercept'], extra)
    instrument.load_strategy_from_file = ld
    replay_logs.load_strategy_from_file = ld
    replay_logs.main(path, fold, out)
    meta = {'fit_run': run, 'fold': fold, 'strategy': path, 'extra': {k: repr(v) for k, v in extra.items()},
            'n_coef': len(fit['coef']), 'intercept': fit['intercept'], 'protocol': 'refit hb25-ols-v1 diagnostic replay'}
    (Path(out) / 'refit_meta.json').write_text(json.dumps(meta, indent=1))
