"""Continuous full-tape replay of recorded runner candidates, attached to the dashboard's "Celá páska" column.

usage: uv run python -m tools.replay_full_tape --dataset-csv data/round3.csv <run-id> [<run-id> ...]

Each run's captured source copy (runs/<id>/source/) is replayed with its recorded constructor params, one account
from the first to the last event, with the runner's execution config. This opens the validation and test segments:
use it only on explicit user authorization and record that in the experiment report. The result goes to
experiments/<hypothesis>/whole-dataset-results.json (the record dashboard.sources.whole_dataset_result matches on
dataset, candidate, source hash, params and seed) and experiments/<hypothesis>/full-tape/<candidate>.json.
Runs sharing candidate, source hash, params and seed are replayed once.
"""
import argparse
import hashlib
import json
from pathlib import Path

from simulator.main import (MAX_POSITION, MAX_POTENTIAL_POSITION, ORDER_ACCEPT_DELAY_MS,
                            POSITION_BREACH_PENALTY_PER_SECOND, load_strategy_from_file)
from simulator.simulator import ExchangeSimulator, SimulationConfig

ROOT = Path(__file__).resolve().parent.parent


def replay(request: dict, run_dir: Path, tape: Path) -> dict:
    candidate = request['candidate']
    source = run_dir / 'source' / candidate['strategy']
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if digest != candidate['source_sha256'][candidate['strategy']]:
        raise ValueError(f'{run_dir.name}: captured source hash does not match the request')
    config = SimulationConfig(
        public_depth=20, max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION,
        position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
        order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS, show_progress=False)
    strategy = load_strategy_from_file(source, parameters=candidate['params'])
    result = ExchangeSimulator(strategy=strategy, config=config).run(tape).model_dump(mode='json')
    return {'sha256': digest, 'result': result}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--dataset-csv', type=Path, required=True)
    parser.add_argument('--member', required=True)
    parser.add_argument('--model', required=True)
    parser.add_argument('--effort', required=True)
    parser.add_argument('runs', nargs='+')
    args = parser.parse_args()
    dataset = hashlib.sha256(args.dataset_csv.read_bytes()).hexdigest()
    done: dict[tuple, float] = {}
    for run_id in args.runs:
        run_dir = ROOT / 'experiments' / 'runs' / run_id
        request = json.loads((run_dir / 'request.json').read_text())
        candidate = request['candidate']
        if request['dataset']['id'] != dataset or candidate['artifacts']:
            raise SystemExit(f'{run_id}: dataset mismatch or external artifacts; not replayable here')
        name, experiment = candidate['candidate'], request['hypothesis']['id']
        key = (experiment, name, candidate['source_sha256'][candidate['strategy']],
               json.dumps(candidate['params'], sort_keys=True), candidate['seed'])
        if key in done:
            print(f'{run_id[-12:]} {name}: same candidate as an earlier run, pnl {done[key]}')
            continue
        replayed = replay(request, run_dir, args.dataset_csv)
        pnl = replayed['result']['pnl']
        done[key] = pnl
        out = ROOT / 'experiments' / experiment
        (out / 'full-tape').mkdir(parents=True, exist_ok=True)
        (out / 'full-tape' / f'{name}.json').write_text(json.dumps(
            {'run': run_id, 'dataset': dataset, 'strategy_sha256': replayed['sha256'],
             'params': candidate['params'], 'result': replayed['result']}, indent=2) + '\n')
        path = out / 'whole-dataset-results.json'
        records = json.loads(path.read_text()) if path.exists() else {'provenance': '', 'results': {}}
        records['provenance'] = (f'{args.member} / {args.model} / {args.effort}. User-authorized continuous '
                                 'full-tape replays (validation and test opened); evidence in full-tape/.')
        records['results'][name] = {
            'dataset': dataset, 'strategy_sha256': replayed['sha256'], 'params': candidate['params'],
            'seed': candidate['seed'], 'pnl': pnl, 'source': f'experiments/{experiment}/full-tape/{name}.json',
            'attribution': {'member': args.member, 'model': args.model, 'reasoning_effort': args.effort}}
        path.write_text(json.dumps(records, indent=2) + '\n')
        print(f'{run_id[-12:]} {name}: pnl {pnl}', flush=True)


if __name__ == '__main__':
    main()
