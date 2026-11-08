"""Replay one strategy on one complete CSV, using its weights unchanged."""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path
import uuid

from simulator.main import main as replay


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('strategy', type=Path)
    parser.add_argument('data', type=Path, help='Plain Insert/Cancel CSV; the entire file is replayed')
    parser.add_argument('--output', type=Path, help='New result directory (default: logs/evaluations/<id>)')
    parser.add_argument('--logs', action='store_true', help='Also write event logs for backtest-explorer')
    args = parser.parse_args()
    for path in (args.strategy, args.data):
        if not path.is_file():
            parser.error(f'File not found: {path}')
    with args.data.open() as file:
        rows = csv.reader(file)
        if not next(rows, None) or not any(rows):
            parser.error('CSV must contain a header and at least one market event')
    output = args.output or Path('logs/evaluations') / (
        datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ-') + uuid.uuid4().hex[:8])
    try:
        output.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        parser.error(f'Output already exists: {output}; choose a new directory')
    replay(['--strategy', str(args.strategy), '--backtest', str(args.data), '--log-dir', str(output)]
           + ([] if args.logs else ['--no-logs']))


if __name__ == '__main__':
    main()
