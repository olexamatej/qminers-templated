"""Compare native no-trade replay with source-book checkpoints."""
import argparse
import hashlib
import json
from pathlib import Path
from simulator.simulator import ExchangeSimulator, SimulationConfig
from tools.validate_backtest_suite import Capture


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--suite', required=True, type=Path)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    if ExchangeSimulator.__module__ != 'simulator._engine_native':
        raise RuntimeError('Native simulator required')
    manifest = json.loads((args.suite / 'manifest.json').read_text())
    config = SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                              position_breach_penalty_per_second=10000, order_accept_delay_ms=5)
    result = {}
    for name, source in manifest['instruments'].items():
        path = args.suite / (name + '.csv')
        with path.open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != source['sha256']:
                raise ValueError(f'{name}: tape hash mismatch')
        capture = Capture()
        replay = ExchangeSimulator(capture, config).run(path)
        if len(capture.at) != 59 or replay.pnl != 0 or replay.fills != 0:
            raise ValueError(f'{name}: incomplete checkpoints or nonzero no-trade result')
        prices = sizes = 0
        for second, actual in capture.at.items():
            reference = tuple(tuple(side) if side else None for side in source['source_quotes'][str(second)])
            sizes += actual == reference
            prices += tuple(side[0] if side else None for side in actual) == tuple(side[0] if side else None for side in reference)
        result[name] = {'checkpoints': 59, 'both_best_prices_match': prices,
                        'both_prices_and_sizes_match': sizes, 'no_trade_fills': replay.fills, 'no_trade_pnl': replay.pnl}
        print(name, result[name])
    if args.report:
        with args.report.open('x') as f:
            json.dump(result, f, indent=2)
            f.write('\n')

if __name__ == '__main__':
    main()
