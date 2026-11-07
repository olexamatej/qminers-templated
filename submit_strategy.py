"""Upload one strategy file and queue its evaluation in the Qminers arena."""

from __future__ import annotations

import argparse
import getpass
import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

API_URL = 'https://arena.qminers.com/api/evaluations/'


def submit_strategy(path: Path, token: str) -> dict:
    if path.suffix.lower() != '.py':
        raise ValueError('Strategy must be a .py file.')
    source = path.read_bytes()
    if not source:
        raise ValueError('Strategy file is empty.')
    token = token.strip()
    if not token:
        raise ValueError('An arena bearer token is required.')

    headers = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'}
    request = Request(
        API_URL + 'upload-url',
        data=json.dumps({'fileSize': len(source)}).encode(),
        headers=headers,
        method='POST',
    )
    with urlopen(request, timeout=60) as response:
        upload = json.load(response)
    upload_url = upload['uploadUrl']
    strategy_path = upload['strategyFilePath']
    if not isinstance(upload_url, str) or urlsplit(upload_url).scheme != 'https':
        raise ValueError('Arena returned an invalid HTTPS upload URL.')
    if not isinstance(strategy_path, str) or not strategy_path:
        raise ValueError('Arena returned an invalid strategy file path.')

    request = Request(
        upload_url,
        data=source,
        headers={'Content-Type': 'text/x-python-script', 'Content-Length': str(len(source))},
        method='PUT',
    )
    with urlopen(request, timeout=60):
        pass

    request = Request(
        API_URL,
        data=json.dumps({'strategyFilePath': strategy_path}).encode(),
        headers=headers,
        method='POST',
    )
    with urlopen(request, timeout=60) as response:
        return json.load(response)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('strategy', type=Path, help='Path to the strategy .py file')
    args = parser.parse_args()
    try:
        token = os.environ.get('QMINERS_TOKEN') or getpass.getpass('Arena bearer token: ')
        result = submit_strategy(args.strategy, token)
    except HTTPError as exc:
        # Do not print the exception URL: storage URLs contain signed credentials.
        parser.exit(1, f'Submission failed: HTTP {exc.code} {exc.reason}.\n')
    except (OSError, URLError, ValueError, KeyError, TypeError, EOFError) as exc:
        parser.exit(1, f'Submission failed ({type(exc).__name__}); check the file, token, connection and API response.\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
