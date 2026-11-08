"""Paired block statistics for two walk-forward runs scored on the identical plan.

Fold totals alone cannot separate a real gain from noise: five folds give a sign test
with no power, and `pnl_se` of one run ignores that both runs see the same tape. This
module differences the saved 1-second PnL curves (`folds/<n>/pnl.csv`) of a candidate and
its baseline, sums the difference into blocks inside each fold (accounts reset per fold,
so blocks never cross folds) and estimates the standard error of the total delta from
the block-to-block variation. Several block lengths are tried and the largest standard
error is reported, which guards against short-range autocorrelation from held inventory.

Read-only: it never runs anything and never opens validation/test outcomes.
"""

import csv
import json
import math
from pathlib import Path

import numpy as np

BLOCK_SECONDS = (30, 60, 150)
VOLATILE_QUANTILE = 0.6  # top 40% of block volatility counts as volatile, as in sprint/windows.py


def _curve(path):
    with Path(path).open(newline='') as stream:
        rows = list(csv.reader(stream))[1:]
    return (np.array([int(t) for t, _ in rows], dtype=np.int64),
            np.array([float(p) for _, p in rows], dtype=np.float64))


def fold_curves(run_dir):
    """Return [(fold, timestamps_us, pnl)] for a completed walk-forward run."""
    run_dir = Path(run_dir)
    outcome = json.loads((run_dir / 'outcome.json').read_text())
    if outcome.get('status') != 'completed' or not outcome.get('folds'):
        raise ValueError(f'{run_dir.name}: not a completed walk-forward run')
    curves = []
    for fold in outcome['folds']:
        times, pnl = _curve(run_dir / 'folds' / str(fold['fold']) / 'pnl.csv')
        final = fold['metrics']['pnl']
        if not len(pnl) or not math.isclose(pnl[-1], final, abs_tol=0.01):
            raise ValueError(f'{run_dir.name}: fold {fold["fold"]} curve does not end at its recorded PnL')
        curves.append((fold['fold'], times, pnl))
    return curves


def _blocks(increments, size):
    """Sum per-second increments into blocks; a short tail joins the previous block."""
    count = max(1, len(increments) // size)
    edges = [i * size for i in range(count)] + [len(increments)]
    return [(edges[i], edges[i + 1], float(increments[edges[i]:edges[i + 1]].sum())) for i in range(count)]


def _volatility(root, dataset):
    """Per-second retrospective volatility from the quant pack, if it matches the dataset."""
    for manifest_path in sorted((Path(root) / 'data/quant').glob('*/manifest.json')):
        try:
            manifest = json.loads(manifest_path.read_text())
            if manifest.get('source_file_sha256') not in (dataset['id'], dataset['original_sha256']):
                continue
            grid = np.load(manifest_path.parent / 'grid_1s.npz')
            seconds = np.rint(grid['t_s']).astype(np.int64)
            mid = grid['mid']
            moves = np.abs(np.diff(mid, prepend=mid[0]))
            moves[~np.isfinite(moves)] = 0.0
            return {'source': str(manifest_path.parent), 'by_second': dict(zip(seconds.tolist(), moves.tolist()))}
        except (OSError, KeyError, ValueError):
            continue
    return None


def block_regimes(root, dataset, intervals_us, size=BLOCK_SECONDS[0]):
    """Label `size`-second blocks of each scored interval calm/volatile, as `paired` does.

    Returns None without a matching quant pack, else {'threshold', 'definition', 'source',
    'volatile': [[bool per block] per interval]}. A short tail joins the previous block.
    """
    volatility = _volatility(root, dataset)
    if volatility is None:
        return None
    moves = volatility['by_second']
    means = []
    for start, end in intervals_us:
        first, last = int(start // 1_000_000), int((end - 1) // 1_000_000)
        seconds = last - first + 1
        count = max(1, seconds // size)
        edges = [first + i * size for i in range(count)] + [last + 1]
        means.append([sum(moves.get(s, 0.0) for s in range(edges[i], edges[i + 1])) / max(1, edges[i + 1] - edges[i])
                      for i in range(count)])
    flat = [m for interval in means for m in interval]
    threshold = float(np.quantile(flat, VOLATILE_QUANTILE)) if flat else 0.0
    return {'threshold': threshold, 'source': volatility['source'], 'block_seconds': size,
            'definition': f'{size} s block mean |Δmid| per second ≥ q{VOLATILE_QUANTILE:g} of scored blocks '
                          '(retrospective, diagnostic only)',
            'volatile': [[m >= threshold for m in interval] for interval in means]}


def _se(blocks):
    values = np.array([b[3] for b in blocks])
    if len(values) < 3:
        return None
    return float(values.std(ddof=1) * math.sqrt(len(values)))


def paired(store, run, baseline, block_seconds=BLOCK_SECONDS, regimes=True):
    """Paired difference of `run` minus `baseline`, from saved curves only."""
    requests = {r: store.request(r) for r in (run, baseline)}
    for identifier, request in requests.items():
        if request.get('final') or request.get('segment', {}).get('name') == 'test':
            raise ValueError(f'{identifier}: final/test runs are excluded from development comparisons')
        if not request.get('evaluation'):
            raise ValueError(f'{identifier}: paired statistics need a walk-forward run')
    if requests[run]['evaluation']['plan_sha256'] != requests[baseline]['evaluation']['plan_sha256']:
        raise ValueError('Runs use different evaluation plans; paired statistics need identical folds')
    candidate, base = fold_curves(store.run_dir(run)), fold_curves(store.run_dir(baseline))
    if [c[0] for c in candidate] != [b[0] for b in base]:
        raise ValueError('Fold IDs differ')
    per_fold, series = [], []
    for (fold, times_c, pnl_c), (_, times_b, pnl_b) in zip(candidate, base):
        if len(times_c) != len(times_b) or not np.array_equal(times_c, times_b):
            raise ValueError(f'Fold {fold}: PnL sample times differ; the runs did not replay the same events')
        increments = np.diff(np.concatenate([[0.0], pnl_c - pnl_b]))
        per_fold.append({'fold': fold, 'delta_pnl': float(pnl_c[-1] - pnl_b[-1])})
        series.append((fold, times_c, increments))
    total = sum(f['delta_pnl'] for f in per_fold)
    by_size = {}
    for size in block_seconds:
        blocks = []
        for fold, times, increments in series:
            blocks += [(fold, int(times[a]), int(times[b - 1]), value) for a, b, value in _blocks(increments, size)]
        by_size[size] = blocks
    errors = {size: _se(blocks) for size, blocks in by_size.items()}
    known = [e for e in errors.values() if e is not None]
    se = max(known) if known else None
    primary = by_size[min(block_seconds)]
    values = np.array([b[3] for b in primary])
    ranked = sorted(primary, key=lambda b: b[3])
    top_positive = sorted((v for v in values if v > 0), reverse=True)[:3]
    largest_abs = sorted(primary, key=lambda b: abs(b[3]), reverse=True)[:3]
    result = {
        'run': run, 'baseline': baseline, 'delta_pnl': total, 'folds': per_fold,
        'block_seconds': list(block_seconds), 'se_by_block_seconds': {str(k): v for k, v in errors.items()},
        'se': se, 't': total / se if se else None,
        'ci95': [total - 1.96 * se, total + 1.96 * se] if se else None,
        'detectable_delta': 2 * se if se else None,
        'blocks': len(primary), 'positive_block_share': float((values > 0).mean()) if len(values) else None,
        'top3_positive_share': float(sum(top_positive) / total) if total > 0 and top_positive else None,
        'delta_without_3_largest_blocks': float(total - sum(b[3] for b in largest_abs)),
        'worst_blocks': [_block(b) for b in ranked[:3]],
        'best_blocks': [_block(b) for b in ranked[::-1][:3]],
    }
    if regimes:
        size = min(block_seconds)
        labels = block_regimes(store.root, requests[run]['dataset'],
                               [f['validation'] for f in requests[run]['evaluation']['folds']], size)
        if labels is None:
            result['regimes'] = {'unavailable': 'build the quant pack: uv run python -m tools.profile_data'}
        else:
            result['regimes'] = _regimes(primary, labels, [c[0] for c in candidate])
    return result


def _block(block):
    fold, start, end, value = block
    return {'fold': fold, 'start_s': round(start / 1e6, 3), 'end_s': round(end / 1e6, 3), 'delta_pnl': value}


def _regimes(blocks, labels, fold_ids):
    """Blocks are in fold order and, per fold, in the same 30 s layout as block_regimes."""
    flags, position = [], {}
    for fold, *_ in blocks:
        index = position.get(fold, 0)
        position[fold] = index + 1
        per_fold = labels['volatile'][fold_ids.index(fold)]
        flags.append(per_fold[min(index, len(per_fold) - 1)])
    result = {'definition': labels['definition'], 'threshold_ticks_per_s': labels['threshold'], 'source': labels['source']}
    for name, members in (('calm', [b for f, b in zip(flags, blocks) if not f]),
                          ('volatile', [b for f, b in zip(flags, blocks) if f])):
        delta = float(sum(b[3] for b in members))
        se = _se(members)
        result[name] = {'blocks': len(members), 'delta_pnl': delta, 'se': se, 't': delta / se if se else None}
    return result


def summary_line(stats):
    """One compact line for tables: Δ, t, 95% CI and how large a change this pair can resolve."""
    if not stats.get('se'):
        return (f"Δ {stats['delta_pnl']:+.0f}; " + ('identical PnL paths' if stats.get('se') == 0 and not stats['delta_pnl']
                                                    else 'too few or constant blocks for an error estimate'))
    low, high = stats['ci95']
    return (f"Δ {stats['delta_pnl']:+.0f}, t {stats['t']:+.2f}, 95% CI [{low:+.0f}, {high:+.0f}], "
            f"detectable ≈ {stats['detectable_delta']:.0f}")


def table(stats):
    """Readable report for one pair."""
    lines = [f"Paired: {stats['run']} − baseline {stats['baseline']}",
             summary_line(stats),
             'SE by block length: ' + ', '.join(f'{k}s {v:.0f}' if v is not None else f'{k}s n/a'
                                                for k, v in stats['se_by_block_seconds'].items())
             + ' (largest is used)',
             f"Blocks ({stats['block_seconds'][0]}s): {stats['blocks']}; positive share "
             f"{stats['positive_block_share']:.0%}; Δ without 3 largest |blocks| {stats['delta_without_3_largest_blocks']:+.0f}"
             + (f"; top-3 positive blocks = {stats['top3_positive_share']:.0%} of Δ" if stats['top3_positive_share'] is not None else ''),
             'Fold deltas: ' + ', '.join(f"{f['fold']}: {f['delta_pnl']:+.0f}" for f in stats['folds'])]
    regimes = stats.get('regimes') or {}
    if 'calm' in regimes:
        lines.append('Regimes: ' + '; '.join(
            f"{name} {regimes[name]['delta_pnl']:+.0f} (t {regimes[name]['t']:+.2f}, {regimes[name]['blocks']} blocks)"
            if regimes[name]['t'] is not None else f"{name} {regimes[name]['delta_pnl']:+.0f}"
            for name in ('calm', 'volatile')) + f" — {regimes['definition']}")
    elif regimes:
        lines.append('Regimes unavailable: ' + regimes['unavailable'])
    lines.append('Worst blocks: ' + ', '.join(f"F{b['fold']} [{b['start_s']}, {b['end_s']}] s {b['delta_pnl']:+.0f}"
                                            for b in stats['worst_blocks']))
    lines.append('Best blocks: ' + ', '.join(f"F{b['fold']} [{b['start_s']}, {b['end_s']}] s {b['delta_pnl']:+.0f}"
                                           for b in stats['best_blocks']))
    if stats.get('t') is not None:
        if abs(stats['t']) < 2:
            lines.append(f"Verdict: indistinguishable from noise at this sample size (|t| < 2). Changes smaller "
                         f"than ≈{stats['detectable_delta']:.0f} cannot be resolved by train PnL; use a lower-variance "
                         f"diagnostic (python experiment.py explain) or a stronger mechanism.")
        else:
            lines.append(f"Verdict: {'gain' if stats['t'] > 0 else 'loss'} is resolved (|t| ≥ 2) on train blocks; "
                         f"still development evidence only.")
    return '\n'.join(lines)
