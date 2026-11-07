"""Phase 2: push-1m candidates G (HB4-take), HB5, V plus HB1/HB2/HB3 parity on the same five blocked folds.

Run from the repository root (native engine, competition settings, same harness as kfold.py):

    .venv/bin/python experiments/r1-20261107-144405z-kfold-blocks/kfold_candidates.py snapshot
    .venv/bin/python experiments/r1-20261107-144405z-kfold-blocks/kfold_candidates.py run --workers 4
    .venv/bin/python experiments/r1-20261107-144405z-kfold-blocks/kfold_candidates.py report

``snapshot`` copies the exact candidate sources (SHA-256 checked) into ``candidates/`` and LufyCZ's HB3 v3
leave-fold-out coefficients into ``hb3_v3_fold_coefs.json``; runs use only these snapshots.

Modes per strategy:
  refit    25-feature forecast COEF/INTERCEPT from ``fold_coefs.json`` (block k fitted on the other blocks,
           60 s purge; identical to LufyCZ's ``coef_cv_f{k}.json`` to 1e-15). HB3 uses its 28-feature
           ``v3_coef_cv_f{k}.json`` (same blocks, purge, target and fit mask, commit 56635fc).
  literal  the file's own COEF/INTERCEPT (25-feature fit on labels ending before 4740 s).
Nothing else is changed per fold; every hyperparameter stays as frozen in the file. ``kfold.py`` is not
modified (``cv.py`` imports it). The pre-registered decision rules are in the README (phase 2) and in
``report`` below; they were written before the run.
"""
from __future__ import annotations

import argparse
import json
import platform
import statistics
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import kfold as K  # noqa: E402

ROOT = K.ROOT
SNAP = HERE / 'candidates'
HB3_COEFS = HERE / 'hb3_v3_fold_coefs.json'
RESULTS = HERE / 'results_phase2.json'
PUSH = Path('/home/dev/projects/personal/qm-mmpush/experiments/r1-20261107-144000z-push-1m')
HB_DIR = 'experiments/r1-20261107-135000z-hybrid-mm'
HB3_COMMIT = '56635fc02d1ade8bb3190d075666ae93c8364837'

# label -> (snapshot file, origin, expected SHA-256)
SOURCES = {
    'G': ('g_hb4_take.py', str(PUSH / 'candidates/hb4_take.py'),
          '789af5578a7263c87ea8512d464797de083825e2d17347ae8a1eb5aeee5cd85d'),
    'HB5': ('hb5.py', str(PUSH / 'candidates/hb5.py'),
            'f2747b98c75305e9d73efcecb9fdb62bce862259ee73be3e5bfa43cc7609bd58'),
    'V': ('v_best_strategy.py', str(PUSH / 'tracks/V/best_strategy.py'),
          '32bba70a02e4e79e2147e6a6599224daabb5c3c17e05e9c0c5fbb532f175ba36'),
    'HB2': ('hb2.py', str(PUSH / 'candidates/hb2.py'),
            '60cea75457ac10957dd64f1a0b46f2e0eef4f392b17d9cff2494d3b32ae4f6be'),
    'HB3': ('hb3.py', f'git:{HB3_COMMIT}:{HB_DIR}/hybrid_mm_hb3.py',
            'c3774aeaa17010e3be673238fefffce761aeb942286d846fc948a4d85459307c'),
}
HB1_PATH = ROOT / 'strategies' / 'hybrid_market_maker.py'
HB1_SHA = '02e34839cabde43c5d5984b17df5c84852a47a79201d1c01a8bf8018313d951e'

# (label, mode, extra params) -- every label/mode runs on all five blocks
CONFIGS = [
    ('HB5', 'refit', {}), ('V', 'refit', {}), ('G', 'refit', {}),
    ('HB5', 'literal', {}), ('V', 'literal', {}), ('G', 'literal', {}),
    ('HB5-entry0', 'refit', {'ENTRY_U': 0.0}),  # parity: must equal V refit block by block
    ('HB3', 'refit-v3', {}),
    ('HB2', 'refit', {}), ('HB2', 'literal', {}),
    ('HB1', 'refit', {}), ('HB1', 'literal', {}),
]

# Expected PnL for parity checks (block index -> value) with their source records.
PARITY = {
    ('HB1', 'refit'): ('phase 1 results.json', None),  # filled from results.json
    ('HB1', 'literal'): ('LufyCZ cv1 "HB1 fixed coef" (56635fc research/ledger/cv1.jsonl)',
                         [106106.0, 113042.0, 117003.0, 114846.0, 108710.0]),
    ('HB3', 'refit-v3'): ('LufyCZ cv11 "v3 K0.4 K3=0.4" (56635fc research/ledger/cv11.jsonl)',
                          [110881.0, 116187.0, 119722.0, 118002.0, 113288.0]),
    ('G', 'literal'): ('push-1m ledger/h2_hb4take.jsonl a, b, c, val',
                       [131274.33, 131521.0, 137109.97, 133309.9, None]),
    ('HB5', 'literal'): ('push-1m ledger/e18_hb5.jsonl a, b, c + h3_hb5.jsonl val',
                         [139169.33, 137594.0, 141711.97, 141106.9, None]),
    ('V', 'literal'): ('push-1m tracks/V/results.jsonl V7|best85 a, b, c',
                       [133458.33, 133381.0, 139433.97, None, None]),
    ('HB2', 'literal'): ('push-1m README/e15 (a, b, c) + ledger/h1_hb2_holdout.jsonl val',
                         [109900.0, 115809.0, 122593.0, 115741.0, None]),
}

IN_BLOCKS = (0, 1, 2)   # B1-B3: hyperparameters of HB1/HB2/G/V/HB5 were chosen on 0-7200 s
OUT_BLOCKS = (3, 4)     # B4-B5: out-of-sample for those hyperparameters (results seen before, not tuned on)
MAX_PENALTY_SHARE = 0.005


def git_show(rev_path: str) -> bytes:
    return subprocess.run(['git', 'show', rev_path], cwd=ROOT, check=True, capture_output=True).stdout


def snapshot() -> None:
    import hashlib
    SNAP.mkdir(exist_ok=True)
    for label, (name, origin, digest) in SOURCES.items():
        data = git_show(origin[4:]) if origin.startswith('git:') else Path(origin).read_bytes()
        got = hashlib.sha256(data).hexdigest()
        if got != digest:
            raise SystemExit(f'{label}: {origin} has SHA-256 {got}, expected {digest}')
        (SNAP / name).write_bytes(data)
        print(f'{label:4s} {digest[:12]} <- {origin}')
    folds = []
    for k in range(5):
        rel = f'{HB_DIR}/research/cv/v3_coef_cv_f{k}.json'
        raw = git_show(f'{HB3_COMMIT}:{rel}')
        d = json.loads(raw)
        assert d['excluded_fold'] == k and d['purge_us'] == K.PURGE_US and d['horizon_us'] == K.HORIZON_US
        folds.append({'block': k, 'source': f'{HB3_COMMIT[:7]}:{rel}', 'source_sha256': hashlib.sha256(raw).hexdigest(),
                      'intercept': d['intercept'], 'coef': d['coef'], 'feats': d['feats'], 'oos_r2': d['oos_r2']})
    HB3_COEFS.write_text(json.dumps({'note': 'LufyCZ cv_fit_v3.py leave-fold-out fits: 5 x 2400 s folds, 60 s purge, '
                                             '1 s label from t+5 ms, fit mask identical to kfold.py fit()',
                                     'folds': folds}, indent=1))
    print('HB3 v3 fold coefficients ->', HB3_COEFS.relative_to(ROOT))


def strategy_path(label: str) -> Path:
    if label == 'HB1':
        return HB1_PATH
    return SNAP / SOURCES[label.split('-')[0]][0]


def fold_params(mode: str, k: int, coefs: dict, v3: dict) -> dict:
    if mode == 'refit':
        f = coefs['folds'][k]
        return {'COEF': f['coef'], 'INTERCEPT': f['intercept']}
    if mode == 'refit-v3':
        f = v3['folds'][k]
        return {'COEF': f['coef'], 'INTERCEPT': f['intercept']}
    return {}


# ---------------------------------------------------------------- run
def run_job(job: dict) -> dict:
    from simulator import main as cli
    from simulator.simulator import ExchangeSimulator, SimulationConfig

    started = time.time()
    start, end = job['window_us']
    out = dict(job)
    try:
        strategy = cli.load_strategy_from_file(ROOT / job['strategy_path'])
        for key, value in job['params'].items():
            if not hasattr(strategy, key):
                raise AttributeError(f'unknown parameter {key}')
            setattr(strategy, key, tuple(value) if isinstance(value, list) else value)
        probe = None
        if hasattr(strategy, 'cal_r'):
            # read-only probe of the online take calibration after every public callback
            probe = {'callbacks': 0, 'min': 1e9, 'below_1': 0, 'takes_off': 0}
            inner = strategy.on_order_book_change
            rmin = strategy.CAL_RMIN

            def probed(snapshot, trades):
                inner(snapshot, trades)
                r = strategy.cal_r
                probe['callbacks'] += 1
                if r < probe['min']:
                    probe['min'] = r
                if r < 1.0:
                    probe['below_1'] += 1
                if r < rmin:
                    probe['takes_off'] += 1
            strategy.on_order_book_change = probed
        config = SimulationConfig(
            public_depth=20, max_position=cli.MAX_POSITION,
            max_potential_position=cli.MAX_POTENTIAL_POSITION,
            position_breach_penalty_per_second=cli.POSITION_BREACH_PENALTY_PER_SECOND,
            order_accept_delay_ms=cli.ORDER_ACCEPT_DELAY_MS)
        sim = ExchangeSimulator(strategy=strategy, config=config)
        result = sim.run(K.DATA, start_us=start if start > 0 else None, end_us=end)
        out['engine'] = type(sim).__module__
        out['result'] = result.model_dump(mode='json')
        out['measured_events'] = sim.measured_events
        if hasattr(strategy, 'stats'):
            out['stats'] = strategy.stats()
        if probe is not None:
            out['cal_probe'] = probe
        out['status'] = 'completed'
    except Exception as exc:  # keep failures as records
        out['status'] = 'failed'
        out['error'] = repr(exc)
    out['seconds'] = round(time.time() - started, 2)
    return out


def run(workers: int) -> None:
    coefs = json.loads(K.COEFS.read_text())
    v3 = json.loads(HB3_COEFS.read_text())
    if K.sha256(HB1_PATH) != HB1_SHA:
        raise SystemExit('HB1 source changed')
    for label, (name, _, digest) in SOURCES.items():
        if K.sha256(SNAP / name) != digest:
            raise SystemExit(f'snapshot {name} does not match {digest}; rerun snapshot')
    jobs = []
    for label, mode, extra in CONFIGS:
        path = strategy_path(label)
        for k, window in enumerate(K.BLOCKS):
            params = fold_params(mode, k, coefs, v3)
            params.update(extra)
            jobs.append({'strategy': label, 'mode': mode, 'strategy_path': str(path.relative_to(ROOT)),
                         'strategy_sha256': K.sha256(path), 'block': k, 'window_us': list(window), 'params': params})
    started = time.time()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        records = []
        for r in pool.map(run_job, jobs):
            res = r.get('result', {})
            print(f"{r['strategy']:10s} {r['mode']:8s} {K.BLOCK_NAMES[r['block']]:14s} {r['status']:9s} "
                  f"pnl={res.get('pnl')} pen={res.get('breach_penalty')} takes={r.get('stats', {}).get('takes')} "
                  f"{r['seconds']}s {r.get('error', '')}", flush=True)
            records.append(r)
    import importlib.metadata as md
    meta = {'phase': 2, 'dataset_sha256': K.DATA_SHA, 'blocks_us': K.BLOCKS, 'purge_us': K.PURGE_US,
            'settings': {'latency_ms': 5, 'public_depth': 20, 'max_position': 100,
                         'max_potential_position': 1000, 'penalty_per_s': 10000},
            'account': 'market-only prefix rebuild, cold start at block start, tape cut at block end, EOF sweep',
            'python': platform.python_version(), 'numpy': md.version('numpy'),
            'script_sha256': K.sha256(Path(__file__)), 'kfold_sha256': K.sha256(HERE / 'kfold.py'),
            'fold_coefs_sha256': K.sha256(K.COEFS), 'hb3_v3_fold_coefs_sha256': K.sha256(HB3_COEFS),
            'sources': {k: {'snapshot': f'candidates/{v[0]}', 'origin': v[1], 'sha256': v[2]} for k, v in SOURCES.items()}
            | {'HB1': {'snapshot': str(HB1_PATH.relative_to(ROOT)), 'sha256': HB1_SHA}},
            'workers': workers, 'wall_seconds': round(time.time() - started, 1),
            'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
    RESULTS.write_text(json.dumps({'meta': meta, 'runs': records}, indent=1))


# ---------------------------------------------------------------- report
def fmt(x: float) -> str:
    return f'{x:,.0f}'.replace(',', ' ')


def pct(x: float) -> str:
    return f'{x:+.1%}'.replace('.', ',')


def mean(xs):
    return statistics.mean(xs)


def report() -> None:
    data = json.loads(RESULTS.read_text())
    runs = data['runs']
    bad = [r for r in runs if r['status'] != 'completed']
    if bad:
        print('FAILED RUNS:', [(r['strategy'], r['mode'], r['block'], r.get('error')) for r in bad])
    cell = {(r['strategy'], r['mode'], r['block']): r for r in runs if r['status'] == 'completed'}
    engines = {r.get('engine') for r in runs}
    phase1 = json.loads(K.RESULTS.read_text())['runs']
    p1 = {(r['strategy'], r['block']): r['result']['pnl'] for r in phase1}

    def pnl(label, mode):
        return [cell[(label, mode, k)]['result']['pnl'] for k in range(5)]

    def pen(label, mode):
        return [cell[(label, mode, k)]['result']['breach_penalty'] for k in range(5)]

    summary = {'engines': sorted(e for e in engines if e), 'parity': [], 'table': {}, 'pairs': {}, 'calibration': {},
               'literal_minus_refit': {}, 'verdict': {}}

    # ---- parity
    PARITY[('HB1', 'refit')] = ('phase 1 results.json', [p1[('HB1', k)] for k in range(5)])
    for (label, mode), (src, exp) in PARITY.items():
        got = pnl(label, mode)
        checks = [(k, e, g, abs(e - g) < 0.01) for k, (e, g) in enumerate(zip(exp, got)) if e is not None]
        ok = all(c[3] for c in checks)
        summary['parity'].append({'strategy': label, 'mode': mode, 'source': src, 'ok': ok,
                                  'checks': [{'block': k, 'expected': e, 'got': g} for k, e, g, _ in checks]})
    e0, v = pnl('HB5-entry0', 'refit'), pnl('V', 'refit')
    summary['parity'].append({'strategy': 'HB5 ENTRY_U=0 vs V', 'mode': 'refit', 'source': 'same run set',
                              'ok': all(abs(a - b) < 0.01 for a, b in zip(e0, v)),
                              'checks': [{'block': k, 'expected': b, 'got': a} for k, (a, b) in enumerate(zip(e0, v))]})
    print('## Parita')
    for p in summary['parity']:
        print(f"- {p['strategy']} {p['mode']}: {'OK' if p['ok'] else 'MISMATCH'} ({p['source']}) "
              + ', '.join(f"B{c['block'] + 1} {c['got']:.2f}/{c['expected']:.2f}" for c in p['checks']))
    print('engines:', summary['engines'])

    # ---- block table
    rows = [('HB5', 'refit'), ('V', 'refit'), ('G', 'refit'), ('HB3', 'refit-v3'), ('HB2', 'refit'), ('HB1', 'refit'),
            ('HB5', 'literal'), ('V', 'literal'), ('G', 'literal'), ('HB2', 'literal'), ('HB1', 'literal')]
    ref_mode = {'refit': 'refit', 'refit-v3': 'refit', 'literal': 'literal'}
    print('\n## Tabulka po blocích')
    print('| Strategie | Forecast | ' + ' | '.join(K.BLOCK_NAMES) + ' | Součet | Medián | Min | Pokuty (max podíl) '
          '| Výhry vs HB1 | Výhry vs HB2 |')
    print('|---|---|' + '---:|' * 5 + '---:|---:|---:|---|---|---|')
    for label, mode in rows:
        p, pe = pnl(label, mode), pen(label, mode)
        rm = ref_mode[mode]
        w1 = sum(a > b for a, b in zip(p, pnl('HB1', rm)))
        w2 = sum(a > b for a, b in zip(p, pnl('HB2', rm)))
        share = max(x / max(abs(y), 1.0) for x, y in zip(pe, p))
        summary['table'][f'{label}|{mode}'] = {'pnl': p, 'penalty': pe, 'sum': sum(p), 'median': statistics.median(p),
                                               'min': min(p), 'max_penalty_share': share, 'wins_vs_HB1': w1,
                                               'wins_vs_HB2': w2,
                                               'penalty_ok': all(x <= MAX_PENALTY_SHARE * max(abs(y), 1.0)
                                                                 for x, y in zip(pe, p))}
        print(f"| {label} | {mode} | " + ' | '.join(fmt(x) for x in p) + f" | {fmt(sum(p))} | "
              f"{fmt(statistics.median(p))} | {fmt(min(p))} | {fmt(sum(pe))} ({share:.2%}) | "
              f"{'—' if label == 'HB1' else f'{w1}/5'} | {'—' if label == 'HB2' else f'{w2}/5'} |")
    for name in ('queue-mm', 'C001'):
        p = [p1[(name, k)] for k in range(5)]
        print(f"| {name} (fáze 1) | — | " + ' | '.join(fmt(x) for x in p) + f" | {fmt(sum(p))} | "
              f"{fmt(statistics.median(p))} | {fmt(min(p))} | — | — | — |")

    # ---- pairwise differences
    def pair(a, ma, b, mb):
        pa, pb = pnl(a, ma), pnl(b, mb)
        diff = [x - y for x, y in zip(pa, pb)]
        rel = [x / y - 1 for x, y in zip(pa, pb)]
        a_in = mean([rel[k] for k in IN_BLOCKS])
        a_out = mean([rel[k] for k in OUT_BLOCKS])
        return {'diff': diff, 'rel': rel, 'wins': sum(d > 0 for d in diff), 'mean_in': a_in, 'mean_out': a_out,
                'ratio': a_out / a_in if a_in > 0 else None,
                'abs_in': mean([diff[k] for k in IN_BLOCKS]), 'abs_out': mean([diff[k] for k in OUT_BLOCKS])}

    pairs = [('HB5', 'G'), ('HB5', 'V'), ('V', 'G'), ('G', 'HB2'), ('HB5', 'HB2'), ('G', 'HB1'), ('HB5', 'HB1'),
             ('HB2', 'HB1'), ('HB3', 'HB2'), ('HB3', 'HB1')]
    print('\n## Párové rozdíly po blocích')
    print('| Pár | Forecast | ' + ' | '.join(n.split()[0] for n in K.BLOCK_NAMES) + ' | Výhry | Ø B1–B3 | Ø B4–B5 '
          '| Poměr B4–B5 / B1–B3 |')
    print('|---|---|' + '---:|' * 5 + '---|---:|---:|---:|')
    for mode in ('refit', 'literal'):
        for a, b in pairs:
            if 'HB3' in (a, b) and mode == 'literal':
                continue
            ma = 'refit-v3' if a == 'HB3' else mode
            mb = 'refit-v3' if b == 'HB3' else mode
            s = pair(a, ma, b, mb)
            summary['pairs'][f'{a}-{b}|{mode}'] = s
            ratio = '—' if s['ratio'] is None else f"{s['ratio']:.2f}".replace('.', ',')
            print(f"| {a}−{b} | {mode} | " + ' | '.join(f"{fmt(d)} ({pct(r)})" for d, r in zip(s['diff'], s['rel']))
                  + f" | {s['wins']}/5 | {pct(s['mean_in'])} | {pct(s['mean_out'])} | {ratio} |")

    # ---- calibration and takes
    print('\n## Kalibrace a takes')
    print('| Strategie | Forecast | Blok | Takes | Take objem | cal_r konec | cal_r min | Callbacky s cal_r<1 '
          '| Takes vypnuté (cal_r<0,3) |')
    print('|---|---|---|---:|---:|---:|---:|---:|---:|')
    for label in ('HB5', 'V', 'G'):
        for mode in ('refit', 'literal'):
            for k in range(5):
                r = cell[(label, mode, k)]
                st, pr = r.get('stats', {}), r.get('cal_probe')
                rec = {'takes': st.get('takes'), 'take_vol': st.get('take_vol'), 'cal_r_end': st.get('cal_r')}
                if pr:
                    rec.update({'cal_r_min': pr['min'], 'below_1_share': pr['below_1'] / pr['callbacks'],
                                'takes_off_share': pr['takes_off'] / pr['callbacks'], 'callbacks': pr['callbacks']})
                summary['calibration'][f'{label}|{mode}|{k}'] = rec
                calcols = (f"{rec['cal_r_end']} | {rec['cal_r_min']:.3f} | {rec['below_1_share']:.1%} | "
                           f"{rec['takes_off_share']:.1%}") if pr else '— | — | — | —'
                print(f"| {label} | {mode} | {K.BLOCK_NAMES[k].split()[0]} | {rec['takes']} | {fmt(rec['take_vol'])} | "
                      f"{calcols} |")

    # ---- literal minus refit (forecast overfit indicator)
    print('\n## Literály − refit (stejná strategie)')
    for label in ('HB1', 'HB2', 'G', 'V', 'HB5'):
        lit, ref = pnl(label, 'literal'), pnl(label, 'refit')
        rel = [a / b - 1 for a, b in zip(lit, ref)]
        s = {'diff': [a - b for a, b in zip(lit, ref)], 'rel': rel,
             'mean_B1_B2': mean(rel[:2]), 'mean_B3_B5': mean(rel[2:]), 'gap': mean(rel[:2]) - mean(rel[2:])}
        summary['literal_minus_refit'][label] = s
        print(f"- {label}: " + ', '.join(f"B{k + 1} {pct(x)}" for k, x in enumerate(rel))
              + f" | Ø B1–B2 {pct(s['mean_B1_B2'])}, Ø B3–B5 {pct(s['mean_B3_B5'])}")

    # ---- pre-registered verdict (rules written in the README before the run)
    P = summary['pairs']
    v = summary['verdict']
    hb5, g, hb2 = pnl('HB5', 'refit'), pnl('G', 'refit'), pnl('HB2', 'refit')
    v['R1_order_all_blocks'] = all(a > b > c for a, b, c in zip(hb5, g, hb2))
    v['R1_blocks_order_holds'] = sum(a > b > c for a, b, c in zip(hb5, g, hb2))

    def take_layer(x):
        s = P[f'{x}-HB2|refit']
        below = sum(d < 0 for d in s['diff'])
        if below or (s['ratio'] is not None and s['ratio'] < 0.6) or s['ratio'] is None:
            return 'overfit'
        return 'partial-shrink' if s['ratio'] < 0.85 else 'stable'
    v['R2_G_vs_HB2'] = take_layer('G')
    v['R2_HB5_vs_HB2'] = take_layer('HB5')

    def stable_gain(a, b):
        s = P[f'{a}-{b}|refit']
        ok = (s['wins'] >= 4 and s['diff'][3] > 0 and s['diff'][4] > 0 and s['mean_in'] > 0
              and s['mean_out'] >= 0.5 * s['mean_in'])
        return 'stable' if ok else 'unstable/in-sample'
    v['R3_HB5_vs_G'] = stable_gain('HB5', 'G')
    v['R3_V_vs_G'] = stable_gain('V', 'G')
    v['R3_HB5_vs_V'] = stable_gain('HB5', 'V')
    s = P['HB5-V|refit']
    v['R3_entry_B1_vs_B2_B5'] = {'B1': s['rel'][0], 'mean_B2_B5': mean(s['rel'][1:])}
    v['R4_forecast_literal_gap_pp'] = {k: round(100 * x['gap'], 2) for k, x in summary['literal_minus_refit'].items()}
    v['R4_flag'] = [k for k, x in summary['literal_minus_refit'].items() if x['gap'] > 0.02]
    v['R5_penalty_ok'] = {k: t['penalty_ok'] for k, t in summary['table'].items()}
    if (v['R2_HB5_vs_HB2'] != 'overfit' and v['R3_HB5_vs_G'] == 'stable' and min(hb5) >= min(g)):
        v['safer_bet'] = 'HB5'
    elif v['R2_G_vs_HB2'] != 'overfit':
        v['safer_bet'] = 'G'
    else:
        v['safer_bet'] = 'HB2'
    print('\n## Verdikt podle předem zapsaných pravidel')
    print(json.dumps(v, indent=1, ensure_ascii=False))
    data['summary'] = summary
    RESULTS.write_text(json.dumps(data, indent=1))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('step', choices=['snapshot', 'run', 'report'])
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    if args.step == 'run':
        if args.workers > 4:
            raise SystemExit('shared machine: at most 4 workers')
        run(args.workers)
    else:
        {'snapshot': snapshot, 'report': report}[args.step]()


if __name__ == '__main__':
    main()
