"""Retain compact D04 survival checkpoints and a hash of the full evidence."""

import argparse
from bisect import bisect_right
import gzip
import hashlib
import json
from pathlib import Path
import shutil


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--archive', required=True, type=Path)
    args = parser.parse_args()
    payload = json.loads(args.input.read_text())
    source_hash = digest(args.input)
    with args.input.open('rb') as source, gzip.open(args.archive, 'xb', compresslevel=6) as target:
        shutil.copyfileobj(source, target)
    for values in payload['result']['limit_lifetimes'].values():
        survival = values.pop('survival')
        durations = [row['duration_us'] for row in survival]
        values['survival_checkpoints'] = []
        for horizon in [0, 5000, 100000, 1000000, 5000000, 60000000]:
            index = bisect_right(durations, horizon) - 1
            probability = survival[index]['survival_probability'] if index >= 0 else 1.0
            values['survival_checkpoints'].append({'duration_us': horizon, 'survival_probability': probability})
        values['survival_rows_in_archive'] = len(survival)
    payload['full_evidence'] = {'path': str(args.archive.resolve()), 'sha256': digest(args.archive),
                              'uncompressed_sha256': source_hash, 'compression': 'gzip',
                              'compactor_sha256': digest(Path(__file__))}
    with args.output.open('x') as target:
        json.dump(payload, target, indent=2, allow_nan=False)
        target.write('\n')


if __name__ == '__main__':
    main()
