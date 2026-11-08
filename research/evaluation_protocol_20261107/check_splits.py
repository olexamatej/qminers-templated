"""Read-only checks for a development split manifest; no strategy execution."""

import argparse
from bisect import bisect_left
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path


def read_times(path):
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    opener = gzip.open if path.suffix == '.gz' else open
    times = []
    with opener(path, 'rt', newline='') as stream:
        for row in csv.DictReader(stream):
            seconds = float(row['Time'])
            if not math.isfinite(seconds) or seconds < 0:
                raise ValueError('Time must be finite and nonnegative')
            times.append(int(round(seconds * 1_000_000)))
    return times, digest


def validate(manifest, times, digest):
    def require(condition, message):
        if not condition:
            raise ValueError(message)

    require(manifest['schema_version'] == 1, 'unsupported schema')
    require(manifest['purpose'] == 'development_only', 'checker supports development manifests only')
    require(manifest['final_evaluation'] is None, 'development data cannot certify an unseen final')
    require(manifest['dataset']['exposure'] == 'already_explored', 'checker does not certify unseen status')
    require(bool(times), 'empty tape')
    require(all(a <= b for a, b in zip(times, times[1:])), 'timestamps decrease; do not sort the tape')
    dataset = manifest['dataset']
    require(digest == dataset['sha256'], 'dataset checksum mismatch')
    require(len(times) == dataset['rows'], 'dataset row count mismatch')
    require((times[0], times[-1]) == (dataset['first_us'], dataset['last_us']), 'dataset time bounds mismatch')
    blocks = manifest['blocks']
    require(bool(blocks), 'no blocks')
    by_id = {}
    cursor = times[0]
    counts = {}
    for block in blocks:
        name, start, end = block['id'], block['start_us'], block['end_us']
        require(name not in by_id, 'duplicate block id')
        require(type(start) is int and type(end) is int, 'bounds must be integer microseconds')
        require(start == cursor and start < end, 'blocks must cover tape contiguously without overlaps')
        count = bisect_left(times, end) - bisect_left(times, start)
        require(count > 0 and count == block['rows'], f'block {name} row count mismatch')
        by_id[name] = block
        counts[name] = count
        cursor = end
    require(cursor == times[-1] + 1, 'last event must be included exactly once')
    for fold in manifest['walk_forward']:
        train, validation = fold['train'], fold['validation']
        require(bool(train) and bool(validation), 'fold needs train and validation')
        require(len(set(train + validation)) == len(train + validation), 'fold repeats a block')
        require(all(name in by_id for name in train + validation), 'unknown fold block')
        for names in (train, validation):
            require(all(by_id[a]['end_us'] == by_id[b]['start_us'] for a, b in zip(names, names[1:])),
                    'fold blocks must be chronological and contiguous')
        require(by_id[train[-1]]['end_us'] <= by_id[validation[0]]['start_us'], 'train reaches validation')
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, default=Path(__file__).with_name('sample_splits.json'))
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    times, digest = read_times(args.repo / manifest['dataset']['path'])
    counts = validate(manifest, times, digest)
    print(json.dumps({'rows': len(times), 'block_rows': counts, 'final_evaluation': None,
                      'unseen_certified': False}, indent=2))


if __name__ == '__main__':
    main()
