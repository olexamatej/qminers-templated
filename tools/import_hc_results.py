"""Publish saved complete R4 hill-climb observations to the dashboard, without replay."""
import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def publish(root=ROOT):
    template = json.loads((root / 'results/baseline-round4.json').read_text())
    first = float(template['dataset']['first_time_s'])
    last = float(template['dataset']['last_time_s'])
    published, errors = [], []
    for directory in sorted((root / 'hc/runs/r4').iterdir()):
        if not directory.is_dir():
            continue
        existing = {'fair_value_rider': 'hc-fair_value_rider', 'baseline_ctfv': 'baseline_ctfv',
                    'ctfv_jump_rider_t1000': 'ctfv-jump-rider-t1000',
                    'ctfv_jump_rider_t300': 'ctfv-jump-rider-t300'}.get(directory.name)
        if existing and (root / 'results' / (existing + '-round4.json')).exists():
            continue  # Already published with the original receipt; local copy lacks metadata.
        try:
            metrics = json.loads((directory / 'result.json').read_text())
            metadata = json.loads((directory / 'metadata.json').read_text())
            wall_path = directory / 'wall.json'
            wall = json.loads(wall_path.read_text()) if wall_path.exists() else {}
            if wall.get('exit', 0) != 0 or Path(metadata['data_file']).name != 'round4_public.csv':
                raise ValueError('not a completed R4 replay')
            with (directory / 'pnl.csv').open() as stream:
                rows = list(csv.DictReader(stream))
            times = [round(first + float(row['elapsed_s']), 6) for row in rows]
            pnl = [float(row['pnl']) for row in rows]
            if (not times or abs(times[-1] - last) > 1e-6
                    or not math.isclose(pnl[-1], metrics['pnl'], abs_tol=1e-7)
                    or any(b <= a for a, b in zip(times, times[1:]))
                    or not all(math.isfinite(v) for v in times + pnl)):
                raise ValueError('incomplete or inconsistent curve')
            spec_path = root / 'hc/v' / (directory.name + '.json')
            spec = json.loads(spec_path.read_text()) if spec_path.exists() else {}
            strategy = root / 'hc/v' / (directory.name + '.py')
            source = str(strategy.relative_to(root)) if strategy.exists() else 'not recorded'
            receipt = {
                'protocol': 'saved-full-train-observation-v1',
                'name': 'HC · ' + directory.name, 'experiment': 'Round 4 · hill climb',
                'claim': 'Uložený souvislý běh celého R4 TRAIN; kontrolní a neúspěšné varianty zahrnuty.',
                'completed_at': None, 'source_commit': 'not recorded',
                'strategy': {'path': source, 'sha256': spec.get('sha256'), 'overrides': spec.get('overrides', {})},
                'dataset': template['dataset'],
                'replay': {**metadata, 'accounts': 1, 'splits': False, 'refit': False, **wall},
                'attribution': {'member': 'neuvedeno', 'model': 'neuvedeno', 'reasoning_effort': 'neuvedeno'},
                'metrics': metrics,
                'checks': {'reached_last_market_event': True, 'final_curve_matches_result': True},
                'evidence': {'source': str(directory.relative_to(root)),
                             'curve_sha256': hashlib.sha256((directory / 'pnl.csv').read_bytes()).hexdigest(),
                             'time_conversion': 'elapsed_s + dataset.first_time_s; rounded to microseconds',
                             'provenance': 'Historical observation; source commit and runner attribution not recorded.'},
            }
            name = 'hc-' + directory.name + '-round4'
            (root / 'results' / (name + '.json')).write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + '\n')
            (root / 'results' / (name + '.curve.json')).write_text(json.dumps({'t': times, 'pnl': pnl}, separators=(',', ':')) + '\n')
            published.append(name)
        except (OSError, ValueError, KeyError, TypeError) as error:
            errors.append(f'{directory.name}: {error}')
    (root / 'results/hc-import-status.json').write_text(json.dumps({
        'protocol': 'hc-import-status-v1', 'published': published, 'errors': errors,
    }, indent=2, ensure_ascii=False) + '\n')
    return published, errors


if __name__ == '__main__':
    published, errors = publish()
    print(json.dumps({'published': len(published), 'errors': errors}, ensure_ascii=False))
    raise SystemExit(bool(errors))
