"""Experiment loop: paired 4-fold CV on B1-B4 against HB1, B5 opened once for the final pick.

Run from the repository root (needs ``kfold.py observe`` once for the tape):

    # one experiment = candidate + HB1 on B1..B4 (HB1 results are cached)
    .venv/bin/python experiments/r1-20261107-144405z-kfold-blocks/cv.py dev --name fairk03 \\
        --candidate strategies/hybrid_market_maker.py --params '{"FAIR_K": 0.3}'

    # list all experiments and verdicts
    .venv/bin/python experiments/r1-20261107-144405z-kfold-blocks/cv.py ledger

    # final selection: opens B5 exactly once for the named experiment vs HB1
    .venv/bin/python experiments/r1-20261107-144405z-kfold-blocks/cv.py final --name fairk03

Blocks: B1-B4 = [0, 9600 s) in 2400 s windows; B5 = [9600, 12000 s) is locked.
Fitted forecast literals are refit per fold on the other dev blocks only (purge PURGE_US
around the held-out block, B5 always excluded). ``--fit`` chooses the fit:

* ``hb1`` (default): HB1's 25-feature linear 1 s forecast -> params COEF, INTERCEPT.
* ``none``: no fitted params; the candidate's own literals are used in every block.
* ``path/to/plugin.py``: a module defining ``fit(ctx, mask) -> dict`` of strategy params.
  ``ctx`` has ts, mid, feats (HB1 causal feature arrays by name), label(h_us) and the
  constants; ``mask`` selects the allowed fit rows. Nothing else of the tape may be used.

Verdict rule (fixed before any experiment): PASS if every block has penalty <= 0.5 % of
|PnL|, mean paired relative gain vs HB1 > +2 %, and the candidate wins 4/4 blocks or wins
3/4 with mean gain > +4 %. Final gate on B5: candidate >= 0.96 x HB1 and penalty ok;
otherwise submit HB1.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import kfold as K  # noqa: E402

ROOT = K.ROOT
DEV_BLOCKS = K.BLOCKS[:4]
FINAL_BLOCK = K.BLOCKS[4]
DEV_NAMES = K.BLOCK_NAMES[:4]
BASELINE_NAME = 'HB1'
BASELINE_PATH = K.STRATEGIES['HB1']
PURGE_US = K.PURGE_US
MIN_MEAN_GAIN = 0.02
STRONG_MEAN_GAIN = 0.04
MAX_PENALTY_SHARE = 0.005
FINAL_TOLERANCE = 0.96


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(Path(path).read_bytes())


# ---------------------------------------------------------------- fitting
class Ctx:
    """Causal per-callback features of the market-only full-tape replay (HB1 feature code)."""

    def __init__(self) -> None:
        import numpy as np
        src = (K.HB_RESEARCH / 'features2.py').read_text().split('b0=np.searchsorted')[0]
        src = src.replace("'logs/hmm/tape_train.npz'", repr(str(K.TAPE)))
        scope: dict = {}
        exec(src, scope)
        self.np = np
        self.ts, self.mid = scope['ts'], scope['mid']
        self.feats = dict(scope['base'])
        self.feats.update(scope['extra'])
        self.purge_us = PURGE_US
        self.final_start_us = FINAL_BLOCK[0]

    def label(self, horizon_us: int):
        """(y, label_end_us): mid change from t+5 ms to t+5 ms+h, as in HB1 fit_v2.py."""
        np, ts, mid = self.np, self.ts, self.mid
        b0 = np.searchsorted(ts, ts + 5000, side='right') - 1
        y = mid[np.searchsorted(ts, ts + 5000 + horizon_us, side='right') - 1] - mid[b0]
        return y, ts + 5000 + horizon_us


def fit_hb1(ctx: Ctx, mask) -> dict:
    np = ctx.np
    spec = importlib.util.spec_from_file_location('hb1_feats', BASELINE_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    cls = next(v for v in vars(mod).values() if isinstance(v, type) and hasattr(v, 'FEATS') and hasattr(v, 'COEF'))
    y, _ = ctx.label(1_000_000)
    X = np.column_stack([np.ones(len(ctx.ts))] + [ctx.feats[k] for k in cls.FEATS])
    yd = y - y[mask].mean()
    beta = np.linalg.lstsq(X[mask], yd[mask], rcond=None)[0]
    return {'COEF': [float(b) for b in beta[1:]], 'INTERCEPT': float(beta[0])}


def fit_masks(ctx: Ctx, horizon_us: int = 1_000_000) -> dict:
    """Allowed fit rows per held-out dev block, and for the final (all dev blocks)."""
    ts = ctx.ts
    _, label_end = ctx.label(horizon_us)
    # never touch B5: label must end before B5 minus purge (features look back <= 60 s)
    dev = label_end < FINAL_BLOCK[0] - PURGE_US
    masks = {}
    for k, (start, end) in enumerate(DEV_BLOCKS):
        masks[k] = dev & ((label_end < start - PURGE_US) | (ts >= end + PURGE_US))
    masks['final'] = dev
    return masks


def resolve_fit(spec: str):
    if spec == 'none':
        return None, 'none'
    if spec == 'hb1':
        return fit_hb1, f'hb1:{sha_file(BASELINE_PATH)}:{sha_file(K.HB_RESEARCH / "features2.py")}'
    path = (ROOT / spec).resolve() if not Path(spec).is_absolute() else Path(spec)
    mod_spec = importlib.util.spec_from_file_location('cv_fit_plugin', path)
    mod = importlib.util.module_from_spec(mod_spec)
    mod_spec.loader.exec_module(mod)
    return mod.fit, f'plugin:{path.name}:{sha_file(path)}'


def fold_params(fit_spec: str, cv_dir: Path) -> dict:
    """Per-fold fitted params (cached by fit identity). Keys '0'..'3' and 'final'."""
    fn, ident = resolve_fit(fit_spec)
    if fn is None:
        return {str(k): {} for k in range(4)} | {'final': {}}
    cache = cv_dir / 'coefs' / f'{sha_bytes(ident.encode())[:16]}.json'
    if cache.exists():
        return json.loads(cache.read_text())['params']
    ctx = Ctx()
    masks = fit_masks(ctx)
    params = {str(k): fn(ctx, m) for k, m in masks.items()}
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps({'fit': ident, 'tape_sha256': sha_file(K.TAPE), 'purge_us': PURGE_US,
                                 'fit_rows': {str(k): int(m.sum()) for k, m in masks.items()},
                                 'params': params}, indent=1))
    return params


# ---------------------------------------------------------------- running
def make_jobs(name, path, params, fitted, blocks):
    jobs = []
    for key, window in blocks:
        merged = dict(fitted[key])
        merged.update(params)  # explicit --params win over fitted literals
        jobs.append({'strategy': name, 'strategy_path': str(path), 'strategy_sha256': sha_file(path),
                     'block': key, 'window_us': list(window), 'params': merged})
    return jobs


def run_jobs(jobs, workers):
    if not jobs:
        return []
    with ProcessPoolExecutor(max_workers=min(workers, len(jobs))) as pool:
        return list(pool.map(K.run_job, jobs))


def baseline_results(cv_dir: Path, blocks, workers) -> dict:
    """HB1 with hb1-fit fold coefficients; deterministic, so cached by identity."""
    fitted = fold_params('hb1', cv_dir)
    jobs = make_jobs(BASELINE_NAME, BASELINE_PATH, {}, fitted, blocks)
    ident = sha_bytes(json.dumps([[j['block'], j['window_us'], j['strategy_sha256'], j['params']] for j in jobs],
                                 sort_keys=True).encode())[:16]
    cache = cv_dir / 'baseline' / f'{ident}.json'
    if cache.exists():
        return {str(r['block']): r for r in json.loads(cache.read_text())}
    records = run_jobs(jobs, workers)
    bad = [r for r in records if r['status'] != 'completed']
    if bad:
        raise SystemExit(f'baseline failed: {bad[0].get("error")}')
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(records, indent=1))
    return {str(r['block']): r for r in records}


def penalty_ok(res: dict) -> bool:
    return res['breach_penalty'] <= MAX_PENALTY_SHARE * max(abs(res['pnl']), 1.0)


def verdict(cand: list, base: list) -> dict:
    rel = [c['pnl'] / b['pnl'] - 1 for c, b in zip(cand, base)]
    diff = [c['pnl'] - b['pnl'] for c, b in zip(cand, base)]
    wins = sum(d > 0 for d in diff)
    mean_rel = statistics.mean(rel)
    pen = all(penalty_ok(c) for c in cand)
    passed = pen and mean_rel > MIN_MEAN_GAIN and (wins == len(cand) or (wins == len(cand) - 1 and mean_rel > STRONG_MEAN_GAIN))
    return {'rel': rel, 'diff': diff, 'wins': wins, 'mean_rel': mean_rel,
            'sd_rel': statistics.stdev(rel) if len(rel) > 1 else 0.0, 'mean_diff': statistics.mean(diff),
            'penalty_ok': pen, 'verdict': 'PASS' if passed else 'FAIL'}


def fmt(x: float) -> str:
    return f'{x:,.0f}'.replace(',', ' ')


def dev(args) -> None:
    cv_dir = Path(args.cv_dir)
    ledger = cv_dir / 'ledger.jsonl'
    names = {json.loads(l)['name'] for l in ledger.read_text().splitlines()} if ledger.exists() else set()
    if args.name in names:
        raise SystemExit(f'experiment name {args.name!r} already in ledger; pick a new name (no overwrites)')
    path = (ROOT / args.candidate).resolve()
    params = json.loads(args.params)
    started = time.time()
    blocks = [(str(k), w) for k, w in enumerate(DEV_BLOCKS)]
    base = baseline_results(cv_dir, blocks, args.workers)
    fitted = fold_params(args.fit, cv_dir)
    records = run_jobs(make_jobs(args.name, path, params, fitted, blocks), args.workers)
    failed = [r for r in records if r['status'] != 'completed']
    entry = {'name': args.name, 'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
             'candidate': str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path), 'candidate_sha256': sha_file(path),
             'params': params, 'fit': args.fit, 'note': args.note, 'cv_sha256': sha_file(Path(__file__)),
             'blocks_us': DEV_BLOCKS, 'purge_us': PURGE_US,
             'candidate_runs': records, 'baseline_runs': [base[str(k)] for k in range(4)],
             'wall_seconds': round(time.time() - started, 1)}
    if failed:
        entry['verdict'] = {'verdict': 'ERROR', 'error': failed[0].get('error')}
        print(f'ERROR: {failed[0].get("error")}')
    else:
        records.sort(key=lambda r: int(r['block']))
        cand = [r['result'] for r in records]
        b = [base[str(k)]['result'] for k in range(4)]
        v = verdict(cand, b)
        entry['verdict'] = v
        print(f'\n{args.name}  vs HB1  ({entry["wall_seconds"]} s)')
        print(f'{"blok":14s} {"kandidát":>10s} {"HB1":>10s} {"rozdíl":>9s} {"rel":>7s} {"pokuta":>7s}')
        for k in range(4):
            print(f'{DEV_NAMES[k]:14s} {fmt(cand[k]["pnl"]):>10s} {fmt(b[k]["pnl"]):>10s} {fmt(v["diff"][k]):>9s} '
                  f'{v["rel"][k]:+7.1%} {fmt(cand[k]["breach_penalty"]):>7s}')
        print(f'výhry {v["wins"]}/4 · průměr {v["mean_rel"]:+.2%} ± {v["sd_rel"]:.2%} · pokuty {"ok" if v["penalty_ok"] else "NAD LIMITEM"} '
              f'· VERDIKT {v["verdict"]}')
    cv_dir.mkdir(parents=True, exist_ok=True)
    with ledger.open('a') as fh:
        fh.write(json.dumps(entry) + '\n')


def show_ledger(args) -> None:
    ledger = Path(args.cv_dir) / 'ledger.jsonl'
    if not ledger.exists():
        print('ledger is empty')
        return
    rows = [json.loads(l) for l in ledger.read_text().splitlines()]
    print(f'{"#":>2s} {"jméno":20s} {"výhry":>5s} {"průměr":>8s} {"sd":>6s} {"verdikt":8s} params')
    for i, e in enumerate(rows, 1):
        v = e['verdict']
        if v['verdict'] == 'ERROR':
            print(f'{i:2d} {e["name"]:20s} {"-":>5s} {"-":>8s} {"-":>6s} ERROR    {v.get("error", "")[:60]}')
            continue
        print(f'{i:2d} {e["name"]:20s} {v["wins"]:>3d}/4 {v["mean_rel"]:+8.2%} {v["sd_rel"]:6.2%} {v["verdict"]:8s} '
              f'{json.dumps(e["params"])[:60]} fit={e["fit"]}')
    lock = Path(args.cv_dir) / 'FINAL_OPENED.json'
    if lock.exists():
        print(f'\nB5 already opened: {json.loads(lock.read_text())["name"]}')


def final(args) -> None:
    cv_dir = Path(args.cv_dir)
    lock = cv_dir / 'FINAL_OPENED.json'
    if lock.exists():
        raise SystemExit(f'B5 was already opened ({json.loads(lock.read_text())["name"]}); it is opened only once')
    ledger = cv_dir / 'ledger.jsonl'
    entries = {json.loads(l)['name']: json.loads(l) for l in ledger.read_text().splitlines()} if ledger.exists() else {}
    if args.name not in entries:
        raise SystemExit(f'{args.name!r} is not in the ledger; run dev first')
    e = entries[args.name]
    if e['verdict']['verdict'] != 'PASS' and not args.force:
        raise SystemExit(f'{args.name} verdict is {e["verdict"]["verdict"]}; use --force to open B5 anyway')
    path = ROOT / e['candidate']
    if sha_file(path) != e['candidate_sha256']:
        raise SystemExit('candidate file changed since its dev run; rerun dev under a new name')
    # write the lock before running so a crash cannot be retried silently
    cv_dir.mkdir(parents=True, exist_ok=True)
    lock.write_text(json.dumps({'name': args.name, 'opened_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                                'block_us': FINAL_BLOCK}, indent=1))
    blocks = [('final', FINAL_BLOCK)]
    base_fit = fold_params('hb1', cv_dir)
    cand_fit = fold_params(e['fit'], cv_dir)
    jobs = make_jobs(BASELINE_NAME, BASELINE_PATH, {}, base_fit, blocks) + make_jobs(args.name, path, e['params'], cand_fit, blocks)
    records = run_jobs(jobs, args.workers)
    base, cand = records[0], records[1]
    out = {'name': args.name, 'baseline_run': base, 'candidate_run': cand}
    if base['status'] != 'completed' or cand['status'] != 'completed':
        out['gate'] = 'ERROR'
        print('ERROR', base.get('error'), cand.get('error'))
    else:
        b, c = base['result'], cand['result']
        ok = c['pnl'] >= FINAL_TOLERANCE * b['pnl'] and penalty_ok(c)
        out['gate'] = 'SUBMIT_CANDIDATE' if ok else 'SUBMIT_HB1'
        print(f'B5 {K.BLOCK_NAMES[4]}: {args.name} {fmt(c["pnl"])} vs HB1 {fmt(b["pnl"])} '
              f'({c["pnl"] / b["pnl"] - 1:+.1%}), pokuta {fmt(c["breach_penalty"])} -> {out["gate"]}')
    lock.write_text(json.dumps(json.loads(lock.read_text()) | out, indent=1))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--cv-dir', default=str(HERE / 'cv'), help='ledger, caches and the B5 lock')
    parser.add_argument('--workers', type=int, default=12)
    sub = parser.add_subparsers(dest='cmd', required=True)
    d = sub.add_parser('dev')
    d.add_argument('--name', required=True)
    d.add_argument('--candidate', required=True)
    d.add_argument('--params', default='{}')
    d.add_argument('--fit', default='hb1', help="hb1 | none | path/to/plugin.py")
    d.add_argument('--note', default='')
    sub.add_parser('ledger')
    f = sub.add_parser('final')
    f.add_argument('--name', required=True)
    f.add_argument('--force', action='store_true')
    args = parser.parse_args()
    {'dev': dev, 'ledger': show_ledger, 'final': final}[args.cmd](args)


if __name__ == '__main__':
    main()
