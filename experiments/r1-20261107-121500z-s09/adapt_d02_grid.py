"""Adapt the verified D02 train grid to S09's canonical causal arrays."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

DATASET = '362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940'
D02_GRID_SHA256 = '6dfc53fa56157fb018ef159d8d834c8d484f4e356e90543e4d7668919b0df81b'
TRAIN_START_US = 8661
TRAIN_END_US = 7_200_000_000
GRID_US = 100_000
GRID_ROWS = 71_999
GRID_FIRST_US = 100_000
GRID_LAST_US = 7_199_900_000
SOURCE_COLUMNS = ('timestamp_us', 'source_timestamp_us', 'mid', 'bid_qty', 'ask_qty',
                  'bid_missing', 'ask_missing')


def _integer(value: str, field: str, allow_empty: bool = False) -> int | None:
    raw = value.strip()
    if not raw and allow_empty:
        return None
    try:
        parsed = int(raw)
    except (ValueError, TypeError) as exc:
        raise ValueError(f'{field} must be an integer') from exc
    if str(parsed) != raw:
        raise ValueError(f'{field} must be a canonical integer')
    return parsed


def _number(value: str, field: str) -> float:
    raw = value.strip()
    if not raw:
        return float('nan')
    try:
        return float(raw)
    except ValueError as exc:
        raise ValueError(f'{field} must be numeric or empty') from exc


def _flag(value: str, field: str) -> bool:
    raw = value.strip().lower()
    if raw in ('1', 'true'):
        return True
    if raw in ('0', 'false'):
        return False
    raise ValueError(f'{field} must be 0/1 or true/false')


def _sha256(path: Path) -> str:
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def adapt_d02_grid(source: Path, output: Path, *, expected_sha256: str = D02_GRID_SHA256,
                   expected_rows: int = GRID_ROWS, expected_first_us: int = GRID_FIRST_US,
                   expected_last_us: int = GRID_LAST_US) -> dict:
    """Validate D02's train grid, map missingness, then write canonical NPZ arrays."""
    source_hash = _sha256(source)
    if source_hash != expected_sha256:
        raise ValueError(f'D02 grid SHA-256 mismatch: expected {expected_sha256}, got {source_hash}')

    times: list[int] = []
    source_times: list[int] = []
    mids: list[float] = []
    bid_qty: list[float] = []
    ask_qty: list[float] = []
    missing: list[bool] = []
    with source.open(newline='') as stream:
        reader = csv.DictReader(stream)
        if not set(SOURCE_COLUMNS) <= set(reader.fieldnames or []):
            raise ValueError(f'D02 grid is missing required columns: {SOURCE_COLUMNS}')
        for row_number, row in enumerate(reader):
            i = row_number
            time_us = _integer(row['timestamp_us'], 'timestamp_us')
            assert time_us is not None
            if not TRAIN_START_US <= time_us < TRAIN_END_US:
                raise ValueError(f'row {i + 2} timestamp is outside the train interval')
            expected_time = GRID_FIRST_US + i * GRID_US
            if time_us != expected_time:
                raise ValueError(f'grid coverage/order mismatch at row {i + 2}: expected {expected_time}, got {time_us}')

            bid_missing = _flag(row['bid_missing'], 'bid_missing')
            ask_missing = _flag(row['ask_missing'], 'ask_missing')
            row_missing = bid_missing or ask_missing
            source_time_us = _integer(row['source_timestamp_us'], 'source_timestamp_us', allow_empty=True)
            source_time_us = -1 if source_time_us is None else source_time_us
            if source_time_us > time_us or source_time_us < -1 or (source_time_us == -1 and not row_missing):
                raise ValueError(f'row {i + 2} source timestamp is outside causal bounds')

            times.append(time_us)
            source_times.append(source_time_us)
            mids.append(_number(row['mid'], 'mid'))
            bid_qty.append(_number(row['bid_qty'], 'bid_qty'))
            ask_qty.append(_number(row['ask_qty'], 'ask_qty'))
            missing.append(row_missing)

    if len(times) != expected_rows:
        raise ValueError(f'grid row count mismatch: expected {expected_rows}, got {len(times)}')
    if times[0] != expected_first_us or times[-1] != expected_last_us:
        raise ValueError(f'grid coverage mismatch: expected [{expected_first_us}, {expected_last_us}], '
                         f'got [{times[0]}, {times[-1]}]')
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    arrays = {
        'time_us': np.asarray(times, dtype=np.int64),
        'source_time_us': np.asarray(source_times, dtype=np.int64),
        'mid': np.asarray(mids, dtype=float),
        'bid_qty': np.asarray(bid_qty, dtype=float),
        'ask_qty': np.asarray(ask_qty, dtype=float),
        'missing': np.asarray(missing, dtype=bool),
    }
    with output.open('xb') as stream:
        np.savez_compressed(stream, **arrays)
    return {
        'dataset': DATASET,
        'source_path': str(source.resolve()),
        'source_sha256': source_hash,
        'adapted_path': str(output.resolve()),
        'adapted_sha256': _sha256(output),
        'rows': len(times),
        'coverage_us': [times[0], times[-1]],
        'train_interval_us': [TRAIN_START_US, TRAIN_END_US],
        'source_timestamp_bounds_us': [min(source_times), max(source_times)],
        'missing_rows': int(np.count_nonzero(missing)),
        'missing_mapping': 'bid_missing OR ask_missing',
        'field_mapping': {
            'time_us': 'timestamp_us', 'source_time_us': 'source_timestamp_us',
            'mid': 'mid', 'bid_qty': 'bid_qty', 'ask_qty': 'ask_qty',
            'missing': 'bid_missing OR ask_missing',
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(adapt_d02_grid(args.input, args.output), indent=2))


if __name__ == '__main__':
    main()
