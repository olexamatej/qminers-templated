"""Single continuous run(s) over the whole public tape (window 'full', 3.3 h) with the strategy's class
defaults (HB3 all-data v3 coefficients = in-sample for the forecast) plus overrides.

    uv run python <this> '{"tagA": {...params}, "tagB": {...}}' [--strategy PATH]

Appends to ledger/full.jsonl. Used for the zero-prior online forecast (coefficients learned from
scratch on the tape, so not in-sample) and for runtime checks of frozen candidates.
"""
import argparse
import json
from pathlib import Path

from cv import STRATEGY, run_many

HERE = Path(__file__).resolve().parent


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('configs')
    ap.add_argument('--strategy', default=STRATEGY)
    ap.add_argument('--workers', type=int, default=3)
    a = ap.parse_args()
    cfg = json.loads(a.configs)
    jobs = [{'strategy': a.strategy, 'params': p, 'window': 'full', 'tag': t} for t, p in cfg.items()]
    res = run_many(jobs, a.workers)
    with (HERE / 'ledger' / 'full.jsonl').open('a') as fh:
        for r in res:
            fh.write(json.dumps(r) + '\n')
            if 'error' in r:
                print(r['tag'], 'ERROR', r['error'][:800])
            else:
                print(f"{r['tag']:<30} pnl={r['pnl']:.0f} pen={r['breach_penalty']:.0f} vol={r['traded_volume']} "
                      f"blocks={r['blocks']} t={r['runtime_s']}s", flush=True)


if __name__ == '__main__':
    main()
