"""Verified D02 artifact adapter. CLI measurement requires coordinator dispatch."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path

from consumer import D02_POLICY, GRID_US, TRAIN_END, TRAIN_START, evaluate
from ofi import GridPoint

GRID_HASH = '6dfc53fa56157fb018ef159d8d834c8d484f4e356e90543e4d7668919b0df81b'
EVENTS_HASH = '993464fa3d582e974cd194db91840723c2b724a67a3d05f2abac6ef0000416ec'
TRAIN_EVENTS = 2_646_627


def sha256(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def _event_positions(path):
    """Only sequence/time are consumed; no event economic field is needed."""
    previous_time = TRAIN_START
    with gzip.open(path, 'rt', newline='') as stream:
        reader = csv.DictReader(stream)
        if not {'sequence', 'timestamp_us'} <= set(reader.fieldnames or ()):
            raise ValueError('missing D02 event position columns')
        for expected, row in enumerate(reader, 1):
            timestamp = int(row['timestamp_us'])
            sequence = int(row['sequence'])
            if sequence != expected or not previous_time <= timestamp < TRAIN_END:
                raise ValueError('invalid TRAIN event sequence/time')
            previous_time = timestamp
            yield sequence, timestamp


def read_grid(grid_path, events_path, *, grid_sha256=GRID_HASH,
              events_sha256=EVENTS_HASH, complete=True):
    """Hash-check before parsing; fixture hashes must be explicitly supplied.

    Supplemental event positions are necessary: valid-transition count alone
    cannot distinguish a quiet window from an omitted invalid transition.
    """
    for path, expected in ((grid_path, grid_sha256), (events_path, events_sha256)):
        if sha256(path) != expected:
            raise ValueError('D02 artifact SHA256 mismatch')
    positions = iter(_event_positions(events_path))
    pending = next(positions, None)
    sequence, source = 0, None
    points = []
    required = {'timestamp_us', 'source_timestamp_us', 'bid', 'ask', 'bid_qty',
                'ask_qty', 'ofi_cumulative', 'bid_missing', 'ask_missing',
                'ofi_valid_transitions'}
    with Path(grid_path).open(newline='') as stream:
        reader = csv.DictReader(stream)
        if not required <= set(reader.fieldnames or ()):
            raise ValueError('missing D02 grid columns')
        for row in reader:
            timestamp = int(row['timestamp_us'])
            if (not TRAIN_START <= timestamp < TRAIN_END or timestamp % GRID_US
                    or (points and timestamp != points[-1].grid_us + GRID_US)):
                raise ValueError('expected contiguous epoch TRAIN grid')
            while pending is not None and pending[1] <= timestamp:
                sequence, source = pending
                pending = next(positions, None)
            source_cell = row['source_timestamp_us']
            row_source = None if source_cell in ('', '-1') else int(source_cell)
            if row_source != source:
                raise ValueError('grid source must match last event at or before t')
            touches = []
            for side in ('bid', 'ask'):
                flag = row[side + '_missing']
                if flag not in ('0', '1'):
                    raise ValueError('invalid side missing flag')
                price = None if row[side] == '' else int(row[side])
                quantity = 0 if row[side + '_qty'] == '' else int(row[side + '_qty'])
                if (flag == '1') != (price is None) or (price is None) != (quantity == 0) or quantity < 0:
                    raise ValueError('inconsistent D02 side missingness')
                touches.append((price, quantity))
            valid = int(row['ofi_valid_transitions'])
            if not 0 <= valid <= sequence:
                raise ValueError('invalid D02 transition counter')
            points.append(GridPoint(timestamp, source, touches[0][0], touches[1][0],
                                    touches[0][1], touches[1][1], int(row['ofi_cumulative']),
                                    valid, sequence))
    # Consume remaining TRAIN event positions to verify coverage, never raw tape.
    if pending is not None:
        sequence = pending[0]
    for sequence, _ in positions:
        pass
    if not points:
        raise ValueError('empty D02 grid')
    if complete and (len(points) != 71999 or points[0].grid_us != GRID_US
                     or points[-1].grid_us != TRAIN_END-GRID_US or sequence != TRAIN_EVENTS):
        raise ValueError('incomplete D02 TRAIN coverage')
    return points


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--grid', type=Path, required=True)
    parser.add_argument('--events', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('output already exists; choose a new evidence path')
    points = read_grid(args.grid, args.events)
    result = evaluate(points, ofi_policy=D02_POLICY)
    result['inputs'] = {'grid': str(args.grid.resolve()), 'grid_sha256': GRID_HASH,
                        'events': str(args.events.resolve()), 'events_sha256': EVENTS_HASH,
                        'event_fields_used': ['sequence', 'timestamp_us'],
                        'producer_source_commit': '947f1faf80447fb8216b8e6a9e08a472251845bd'}
    with args.output.open('x') as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write('\n')


if __name__ == '__main__':
    main()
