"""Fetch one of our own public evaluation receipts, source and result archive.

Signed storage URLs and personal metadata are not retained. Archive entries are
listed in place; no implicit extraction or execution occurs.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import zipfile
from datetime import datetime, timezone
from urllib.request import Request, urlopen

API = 'https://arena.qminers.com/api/evaluations/'
ROUND2 = 'a717d948-0703-4a36-b0ce-c6c6b1660da6'
MAX_ARCHIVE_BYTES = 2 * 1024 * 1024 * 1024


def digest(path: Path) -> str:
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def download(url: str, output: Path, cap: int) -> None:
    if output.exists():
        raise FileExistsError(f'Refusing to overwrite {output}')
    partial = output.with_suffix(output.suffix + '.part')
    try:
        with urlopen(url, timeout=120) as response, partial.open('xb') as handle:
            total = 0
            for chunk in iter(lambda: response.read(8 * 1024 * 1024), b''):
                total += len(chunk)
                if total > cap:
                    raise ValueError(f'Download exceeds {cap} bytes')
                handle.write(chunk)
        partial.replace(output)
    except BaseException:
        if partial.exists():
            partial.unlink()
        raise


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('evaluation_id')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--archive', type=Path, required=True)
    args = parser.parse_args()
    token = os.environ.get('QMINERS_TOKEN', '').strip()
    if not token:
        raise SystemExit('QMINERS_TOKEN required')
    request = Request(API + args.evaluation_id, headers={'Authorization': f'Bearer {token}'})
    with urlopen(request, timeout=60) as response:
        data = json.load(response)
    if data.get('id') != args.evaluation_id or data.get('roundId') != ROUND2:
        raise ValueError('Evaluation identity mismatch')
    strategy_url = data.pop('strategyFile')
    results_url = data.pop('resultFileZip')
    data.pop('createdBy', None)
    args.out.mkdir(parents=True, exist_ok=False)
    (args.out / 'evaluation.safe.json').write_text(json.dumps(data, indent=2) + '\n')
    strategy_path = args.out / 'strategy.py'
    download(strategy_url, strategy_path, 1_048_576)
    download(results_url, args.archive, MAX_ARCHIVE_BYTES)
    entries = []
    with zipfile.ZipFile(args.archive) as archive:
        for info in archive.infolist():
            name = info.filename
            if name.startswith(('/', '\\')) or '..' in Path(name).parts or '\x00' in name:
                raise ValueError(f'Unsafe archive path: {name!r}')
            entries.append({'name': name, 'bytes': info.file_size, 'compressed_bytes': info.compress_size,
                            'crc32': f'{info.CRC:08x}', 'compression': info.compress_type})
        bad = archive.testzip()
        if bad is not None:
            raise ValueError(f'Archive CRC failure: {bad}')
    receipt = {
        'retrieved_utc': datetime.now(timezone.utc).isoformat(),
        'evaluation_id': args.evaluation_id,
        'evaluation_score': data.get('score'),
        'evaluation_status': data.get('status'),
        'source_sha256': digest(strategy_path),
        'source_bytes': strategy_path.stat().st_size,
        'archive_sha256': digest(args.archive),
        'archive_bytes': args.archive.stat().st_size,
        'archive_crc_verified': True,
        'archive_entries': entries,
        'signed_urls_retained': False,
        'created_by_personal_metadata_retained': False,
        'attribution': {'member': 'LufyCZ', 'model': 'kimi', 'reasoning_effort': 'xhigh'},
    }
    (args.out / 'archive-verification.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
