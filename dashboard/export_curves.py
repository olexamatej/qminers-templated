"""Copy saved development curves into the dashboard's existing Git-backed store."""
import argparse
import hashlib
import json
from pathlib import Path

from .sources import SERIES_LIMIT, Sources, read_bytes


def export(root, logs_roots=()):
    sources = Sources(root, logs_roots)
    destination = Path(root) / 'experiments/baseline-curves'
    records, unavailable = [], []
    for run in sources.runs():
        if run.status != 'completed' or run.split not in ('train', 'validation') or run.request.get('final'):
            continue
        contents = None
        for directory in sources.log_paths(run):
            try:
                pair = {name: read_bytes(directory / name, SERIES_LIMIT)
                        for name in ('pnl.csv', 'fills.csv')}
            except (OSError, ValueError):
                continue
            if all(hashlib.sha256(data).hexdigest() == run.outcome.get('output_sha256', {}).get(name)
                   for name, data in pair.items()):
                contents = pair
                break
        if contents is None:
            unavailable.append(run.id)
            continue
        target = destination / run.id
        target.mkdir(parents=True, exist_ok=True)
        for name, data in contents.items():
            if (target / name).exists() and read_bytes(target / name, SERIES_LIMIT) != data:
                raise ValueError(f'Existing curve differs: {run.id}/{name}')
            (target / name).write_bytes(data)
        records.append({'run': run.id, 'dataset': run.dataset, 'split': run.split,
                        'sha256': {name: hashlib.sha256(data).hexdigest() for name, data in contents.items()}})
    manifest = {'schema': 'dashboard-saved-curves-v1', 'runs': records,
                'unavailable_historical_runs': unavailable,
                'source': 'Original pnl.csv and fills.csv, byte-identical to outcome.output_sha256; no simulation reruns.'}
    destination.mkdir(parents=True, exist_ok=True)
    (destination / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path.cwd())
    parser.add_argument('--logs-root', type=Path, action='append', default=[])
    args = parser.parse_args()
    manifest = export(args.root, args.logs_root)
    print(json.dumps({'exported': len(manifest['runs']),
                      'unavailable_historical_runs': len(manifest['unavailable_historical_runs'])}))


if __name__ == '__main__':
    main()
