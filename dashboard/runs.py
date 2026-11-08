"""Read completed full-TRAIN replay receipts and their saved chart curves."""

import json
import math
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / 'results'


def load(directory: Path = RESULTS) -> tuple[dict, list[str]]:
    runs, errors = {}, []
    for path in sorted(directory.glob('*.json')):
        if path.name.endswith('.curve.json'):
            continue
        try:
            receipt = json.loads(path.read_text())
            protocol = receipt.get('protocol')
            if protocol == 'hc-import-status-v1':
                for message in receipt['errors']:
                    name = message.split(':', 1)[0]
                    run_id = 'hc-' + name + '-round4'
                    row = dict(id=run_id, name='HC · ' + name, candidate=name,
                               experiment='Round 4 · hill climb', revision='not recorded',
                               claim='Nedokončený nebo neúplně uložený pokus.', split='train',
                               status='unfinished', created=None, params={}, strategy='not recorded',
                               author=None, metrics={}, whole_dataset=None, note=None,
                               warnings=[message], error=message, curve='Křivka není ověřená')
                    runs[run_id] = {'row': row, 'receipt': {'dataset': {'last_time_s': 0},
                                    'replay': {}, 'source_commit': 'not recorded'},
                                    'curve': None, 'paths': [str(path)]}
                continue
            if protocol not in ('continuous-full-tape-fixed-weights-v1', 'saved-full-train-observation-v1'):
                continue
            if receipt['dataset']['scope'] != 'entire-public-dataset-is-train':
                raise ValueError('Expected the entire TRAIN dataset')
            complete = (receipt['checks'].get('exit_code') == 0 if protocol == 'continuous-full-tape-fixed-weights-v1'
                        else receipt['checks'].get('reached_last_market_event') is True)
            if not complete:
                raise ValueError('Replay did not complete')
            curve = None
            curve_status = 'Křivka není uložená'
            curve_path = path.with_name(path.stem + '.curve.json')
            if curve_path.exists():
                curve = json.loads(curve_path.read_text())
                times, pnl = curve['t'], curve['pnl']
                if not times or len(times) != len(pnl):
                    raise ValueError('Invalid curve lengths')
                if not all(math.isfinite(v) for v in [*times, *pnl]):
                    raise ValueError('Nonfinite curve value')
                if any(b <= a for a, b in zip(times, times[1:])):
                    raise ValueError('Curve timestamps must increase')
                if not math.isclose(pnl[-1], receipt['metrics']['pnl'], abs_tol=1e-7):
                    raise ValueError('Final curve PnL differs from replay')
                if not math.isclose(times[-1], float(receipt['dataset']['last_time_s']), abs_tol=1e-6):
                    raise ValueError('Curve does not reach the last market event')
                if 'inventory' in curve:
                    inventory = curve['inventory']
                    if len(inventory) != len(times) or not all(math.isfinite(v) for v in inventory):
                        raise ValueError('Invalid inventory curve')
                curve_status = 'ověřeno'
            author = {**receipt['attribution'], 'estimated': False, 'credited': None}
            row = dict(id=path.stem, name=receipt.get('name', path.stem), candidate=receipt.get('name', path.stem),
                       experiment=receipt.get('experiment', 'Round 4 baseline'),
                       revision=receipt['source_commit'], claim=receipt.get('claim', 'Celý R4 TRAIN dataset, původní váhy bez refitu.'),
                       split='train', status='completed', created=receipt['completed_at'],
                       params=receipt['strategy'].get('overrides', {}), strategy=receipt['strategy']['path'], author=author,
                       metrics=receipt['metrics'], whole_dataset={'pnl': receipt['metrics']['pnl'], 'source': str(path.name)},
                       note=None, warnings=[] if curve else [curve_status], error='', curve=curve_status)
            runs[path.stem] = {'row': row, 'receipt': receipt, 'curve': curve,
                               'paths': [str(path), str(curve_path)] if curve else [str(path)]}
        except (OSError, ValueError, KeyError, TypeError) as error:
            errors.append(f'{path.name}: {error}')
    return runs, errors
