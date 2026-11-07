"""Train-only D1 byproduct; run from repository root with python -m research.r2_toxicity_model_20261107.tox2_fit_folds."""
from pathlib import Path
import json
import argparse
from experiment_tools import hb25, tox
from experiment_tools.time_splits import make_folds


def main():
    root = Path(__file__).resolve().parents[2]
    target = root / 'research/r2_toxicity_model_20261107'
    cache = root / 'logs/tox2-fit-folds/training'
    folds = make_folds('expanding', start_us=67, end_us=3_600_000_000)
    parser = argparse.ArgumentParser()
    parser.add_argument('--reuse-cache', action='store_true', help='Reuse this script’s unchanged HB25 prefix cache')
    args = parser.parse_args()
    if args.reuse_cache:
        extraction = json.loads((cache / 'extraction.json').read_text())
        if extraction['end_exclusive_us'] != max(f.training[0][1] for f in folds):
            raise ValueError('Cached prefix cutoff differs from the default plan')
    else:
        hb25.prepare(root / 'data/snapshots/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.csv',
                 cache, max(f.training[0][1] for f in folds))
    results = []
    for fold in folds:
        directory = root / 'logs/tox2-fit-folds-s2' / str(fold.fold)
        directory.mkdir(parents=True, exist_ok=True)
        result = {'fold': fold.to_dict(), **tox.fit_v2(fold, cache, directory)}
        results.append(result)
        print(json.dumps(result), flush=True)
    hb25.save(target / 'tox2_fits.json', results)


if __name__ == '__main__':
    main()
