"""Fetch public Round 2 scouting inputs and independently verify the tape.

Run locally with QMINERS_TOKEN in the environment. Bearer credentials and signed
object URLs are used in memory only and are never written to artifacts.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlsplit

API = 'https://arena.qminers.com/api'
ROUND_ID = 'a717d948-0703-4a36-b0ce-c6c6b1660da6'
EXPECTED_HEADER = ['Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan']
CANONICAL_SHA256 = '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
CANONICAL_ROWS = 2_193_064


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(8 * 1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def get_json(path: str, token: str) -> dict | list:
    request = Request(API + path, headers={'Authorization': f'Bearer {token}'})
    with urlopen(request, timeout=60) as response:
        return json.load(response)


def download(url: str, destination: Path) -> dict:
    if destination.exists():
        raise FileExistsError(f'Refusing to overwrite existing input: {destination}')
    partial = destination.with_suffix(destination.suffix + '.part')
    if partial.exists():
        raise FileExistsError(f'Refusing to overwrite partial input: {partial}')
    host = urlsplit(url).hostname
    digest = hashlib.sha256()
    size = 0
    try:
        with urlopen(url, timeout=120) as response, partial.open('xb') as output:
            content_type = response.headers.get('Content-Type')
            for chunk in iter(lambda: response.read(8 * 1024 * 1024), b''):
                output.write(chunk)
                digest.update(chunk)
                size += len(chunk)
        partial.replace(destination)
    except BaseException:
        if partial.exists():
            partial.unlink()
        raise
    return {'bytes': size, 'sha256': digest.hexdigest(), 'content_type': content_type,
            'public_download_host': host, 'signed_url_retained': False}


def time_to_us(text: str) -> int:
    whole, dot, fraction = text.partition('.')
    if not whole or not whole.isdigit() or (dot and not fraction.isdigit()):
        raise ValueError(f'Unsupported Time field: {text!r}')
    if len(fraction) > 6 and any(char != '0' for char in fraction[6:]):
        raise ValueError(f'Time is not an integer number of microseconds: {text!r}')
    return int(whole) * 1_000_000 + int((fraction + '000000')[:6])


def normalized_event(row: list[str]) -> tuple:
    timestamp = time_to_us(row[0])
    operation = row[1]
    order_id = int(row[2])
    if operation == 'Cancel':
        if any(row[index] for index in (3, 4, 5, 6)):
            raise ValueError('Cancel Side/Volume/Price/Lifespan fields must be blank')
        return (timestamp, operation, order_id, '', None, None, '')
    if operation == 'Insert':
        return (timestamp, operation, order_id, row[3], int(row[4]), int(row[5]), row[6])
    raise ValueError(f'unknown Operation {operation!r}')


def verify_tape(path: Path, canonical: Path) -> dict:
    errors: list[str] = []
    counts = Counter()
    order_ids: set[int] = set()
    seen_row_hashes: set[int] = set()
    prefix_raw_mismatches: list[dict] = []
    prefix_normalized_mismatches: list[dict] = []
    previous_us = None
    min_us = None
    max_us = None
    first_row = None
    last_row = None
    canonical_seen = 0
    with path.open('r', newline='') as handle, canonical.open('r', newline='') as reference:
        reader = csv.reader(handle)
        old_reader = csv.reader(reference)
        header = next(reader, None)
        old_header = next(old_reader, None)
        if header != EXPECTED_HEADER:
            errors.append(f'bad new header: {header!r}')
        if old_header != EXPECTED_HEADER:
            errors.append(f'bad canonical header: {old_header!r}')
        for line_number, row in enumerate(reader, start=2):
            counts['rows'] += 1
            if len(row) != 7:
                errors.append(f'line {line_number}: expected 7 fields, got {len(row)}')
                if len(errors) >= 20:
                    break
                continue
            if first_row is None:
                first_row = row
            last_row = row
            try:
                event = normalized_event(row)
                timestamp, operation, order_id, side, volume, price, lifespan = event
                if operation == 'Insert':
                    if side not in ('B', 'A'):
                        raise ValueError(f'unknown Side {side!r}')
                    if lifespan not in ('G', 'F'):
                        raise ValueError(f'unknown Lifespan {lifespan!r}')
                    if volume <= 0 or price <= 0:
                        raise ValueError('Insert Volume and Price must be positive')
                if order_id < 0:
                    raise ValueError('OrderId must be nonnegative')
                if previous_us is not None and timestamp < previous_us:
                    counts['decreasing_time_rows'] += 1
                    if len(errors) < 20:
                        errors.append(f'line {line_number}: Time decreased')
                else:
                    counts['nondecreasing_time_rows'] += 1
                if previous_us == timestamp:
                    counts['duplicate_timestamp_rows'] += 1
                previous_us = timestamp
                min_us = timestamp if min_us is None else min(min_us, timestamp)
                max_us = timestamp if max_us is None else max(max_us, timestamp)
                if operation == 'Insert':
                    counts[f'insert_{lifespan}'] += 1
                    if order_id in order_ids:
                        counts['duplicate_insert_order_id_rows'] += 1
                    order_ids.add(order_id)
                else:
                    counts['cancels'] += 1
                    if order_id not in order_ids:
                        counts['cancel_without_prior_insert_id_rows'] += 1
                counts[f'operation_{operation}'] += 1
                counts[f'side_{side}'] += 1
                counts[f'lifespan_{lifespan}'] += 1
                # A 128-bit fingerprint makes exact row duplicates detectable without
                # retaining millions of CSV rows in memory. Collision probability is negligible;
                # the canonical prefix join below is exact, not fingerprint based.
                fingerprint = int.from_bytes(hashlib.blake2b('\x1f'.join(row).encode(), digest_size=16).digest(), 'big')
                if fingerprint in seen_row_hashes:
                    counts['duplicate_full_row_fingerprint_rows'] += 1
                seen_row_hashes.add(fingerprint)
                if counts['rows'] <= CANONICAL_ROWS:
                    old_row = next(old_reader, None)
                    canonical_seen += 1
                    if old_row is None:
                        if len(prefix_raw_mismatches) < 10:
                            prefix_raw_mismatches.append({'row': counts['rows'], 'error': 'canonical ended early'})
                    else:
                        if row != old_row and len(prefix_raw_mismatches) < 10:
                            prefix_raw_mismatches.append({'row': counts['rows'], 'new': row, 'canonical': old_row})
                        try:
                            old_event = normalized_event(old_row)
                            if event != old_event and len(prefix_normalized_mismatches) < 10:
                                prefix_normalized_mismatches.append({'row': counts['rows'], 'new': row, 'canonical': old_row})
                        except (ValueError, IndexError) as exc:
                            if len(prefix_normalized_mismatches) < 10:
                                prefix_normalized_mismatches.append({'row': counts['rows'], 'error': str(exc)})
            except (ValueError, IndexError) as exc:
                counts['invalid_rows'] += 1
                if len(errors) < 20:
                    errors.append(f'line {line_number}: {exc}')
    counts['canonical_rows_joined'] = canonical_seen
    counts['unique_insert_order_ids'] = len(order_ids)
    if canonical_seen != CANONICAL_ROWS:
        errors.append(f'canonical joined {canonical_seen} rows, expected {CANONICAL_ROWS}')
    if counts['decreasing_time_rows']:
        errors.append('timestamps are not nondecreasing')
    if counts['invalid_rows']:
        errors.append('invalid event rows found')
    if max_us is None or max_us + 1 < 5_999_996_014:
        errors.append(f'new tape ends before the canonical exclusive 100-minute endpoint: {max_us}')
    verification = {
        'generated_utc': utc_now(),
        'new_file': str(path.resolve()),
        'canonical_file': str(canonical.resolve()),
        'canonical_expected_sha256': CANONICAL_SHA256,
        'canonical_actual_sha256': sha256_file(canonical),
        'canonical_expected_rows': CANONICAL_ROWS,
        'counts': dict(sorted(counts.items())),
        'range_us': [min_us, max_us],
        'first_event': first_row,
        'last_event': last_row,
        'coverage_note': 'Curve alignment is supported only through 5999.996014 seconds; any 6000-12000 second leaderboard curves lack a newly downloaded event tape here.',
        'header': EXPECTED_HEADER,
        'canonical_prefix_raw_events_equal': not prefix_raw_mismatches,
        'canonical_prefix_normalized_events_equal': not prefix_normalized_mismatches,
        'canonical_prefix_raw_mismatch_examples': prefix_raw_mismatches,
        'canonical_prefix_normalized_mismatch_examples': prefix_normalized_mismatches,
        'errors': errors,
        'accepted_for_curve_alignment': not errors and not prefix_normalized_mismatches,
    }
    return verification


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--canonical', type=Path, required=True)
    parser.add_argument('--download-output', type=Path, required=True)
    parser.add_argument('--evidence', type=Path, required=True)
    parser.add_argument('--verify-existing', action='store_true',
                        help='Do not download again; verify the existing byte-frozen input instead')
    args = parser.parse_args()
    token = os.environ.get('QMINERS_TOKEN', '').strip()
    if not token:
        raise SystemExit('QMINERS_TOKEN is required in the environment')
    args.evidence.mkdir(parents=True, exist_ok=True)
    retrieval_started = utc_now()
    leaderboard_bytes = json.dumps(get_json(f'/rounds/{ROUND_ID}/leaderboard', token), separators=(',', ':')).encode()
    rounds = get_json('/rounds', token)
    round_matches = [item for item in rounds if item.get('id') == ROUND_ID]
    if len(round_matches) != 1:
        raise ValueError('Explicit Round 2 identity is absent; refusing to mix rounds')
    round_data = round_matches[0]
    # The historical-round API retains the identity but not a fresh download URL.
    # Supply an unexpired organizer-issued signed URL through memory only.
    download_url = os.environ.get('ROUND2_PUBLIC_URL', '').strip()
    if not args.verify_existing:
        if not download_url or urlsplit(download_url).scheme != 'https':
            raise ValueError('ROUND2_PUBLIC_URL must contain the organizer HTTPS download URL')
        if urlsplit(download_url).path != '/backtests/public/b37ca084-2486-4ea5-bf65-c8cf910bb741/round2_public.csv':
            raise ValueError('Download object identity is not the organizer Round 2 public tape')
    leaderboard_path = args.evidence / 'public-leaderboard.raw.json'
    round_path = args.evidence / 'public-round.safe.json'
    leaderboard_path.write_bytes(leaderboard_bytes)
    round_path.write_text(json.dumps(round_data, indent=2, sort_keys=True) + '\n')
    if args.verify_existing:
        download_receipt = {
            'bytes': args.download_output.stat().st_size,
            'sha256': sha256_file(args.download_output),
            'content_type': 'text/csv',
            'public_download_host': 'qminers-hackathon-dev.cd8ed859c7ff0efa709c945b2c222600.r2.cloudflarestorage.com',
            'signed_url_retained': False,
            'reused_existing_byte_frozen_file': True,
        }
    else:
        download_receipt = download(download_url, args.download_output)
    verification = verify_tape(args.download_output, args.canonical)
    verification.update(download_receipt)
    verification['canonical_identity_verified'] = verification['canonical_actual_sha256'] == CANONICAL_SHA256
    if not verification['canonical_identity_verified']:
        verification['errors'].append('canonical SHA-256 mismatch')
        verification['accepted_for_curve_alignment'] = False
    verification_name = 'download-verification-v3.json' if args.verify_existing else 'download-verification.json'
    (args.evidence / verification_name).write_text(json.dumps(verification, indent=2, sort_keys=True) + '\n')
    retrieval = {
        'retrieval_started_utc': retrieval_started,
        'retrieval_finished_utc': utc_now(),
        'round_id': ROUND_ID,
        'leaderboard_endpoint': f'/api/rounds/{ROUND_ID}/leaderboard',
        'round_endpoint': '/api/rounds (filter by immutable Round 2 ID)',
        'leaderboard_sha256': hashlib.sha256(leaderboard_bytes).hexdigest(),
        'leaderboard_bytes': len(leaderboard_bytes),
        'credentials_retained': False,
        'signed_urls_retained': False,
        'canonical_csv_sha256_verified_before_download': sha256_file(args.canonical) == CANONICAL_SHA256,
        'attribution': {'member': 'LufyCZ', 'model': 'kimi', 'reasoning_effort': 'xhigh'},
    }
    (args.evidence / 'retrieval.json').write_text(json.dumps(retrieval, indent=2, sort_keys=True) + '\n')
    print(json.dumps({'retrieval': retrieval, 'verification': verification}, indent=2, sort_keys=True))
    if not verification['accepted_for_curve_alignment']:
        sys.exit(2)


if __name__ == '__main__':
    main()
