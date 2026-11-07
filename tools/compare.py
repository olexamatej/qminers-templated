"""Backtest several strategies on several data files in parallel and print one comparison table.

    uv run python tools/compare.py -s strategies/*.py -d data/*.csv
    uv run python tools/compare.py -s strategies/archive/round1/market_maker.py -d data/sample.csv \
        --set edge=0.5,1,2 --set flow_skew=0,0.1

`--start/--end SECONDS` replay only that window of the tape: the engine rebuilds the book
from the earlier rows, then the strategy starts flat (as `experiment.py run --split` does).

`--after SECONDS` adds a column with the PnL earned after that point, for out-of-sample
checks: tune on a prefix of a tape, then validate on the rest of the full tape (a suffix
alone would start from an empty book).

Each `--set name=v1,v2,...` overrides a field of the strategy's `params` dataclass
(see `MarketMakerParams`); several `--set`s run every combination. Runs use the same
engine settings as `exchange-simulator` but write no logs, so they are as fast as
`--no-logs`. This is local tooling, not a submission: it may import anything.
"""

from __future__ import annotations

import argparse
import ast
import dataclasses
import itertools
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from simulator.main import (
    MAX_POSITION,
    MAX_POTENTIAL_POSITION,
    ORDER_ACCEPT_DELAY_MS,
    POSITION_BREACH_PENALTY_PER_SECOND,
    load_strategy_from_file,
)
from simulator.models import SimulationResult
from simulator.simulator import ExchangeSimulator, SimulationConfig

type Overrides = dict[str, object]


@dataclass(frozen=True)
class Job:
    strategy: Path
    data: Path
    overrides: Overrides
    after_s: float | None = None
    start_s: float | None = None
    end_s: float | None = None


def run_job(job: Job) -> tuple[Job, SimulationResult, float | None]:
    """Run one backtest in this process; return its result and the PnL earned after `job.after_s`."""
    strategy = load_strategy_from_file(job.strategy)
    if job.overrides:
        params = getattr(strategy, 'params', None)
        if params is None or not dataclasses.is_dataclass(params):
            raise SystemExit(f'{job.strategy} has no `params` dataclass to apply --set to')
        strategy.params = dataclasses.replace(params, **job.overrides)  # type: ignore[attr-defined]
    config = SimulationConfig(
        max_position=MAX_POSITION,
        max_potential_position=MAX_POTENTIAL_POSITION,
        position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
        order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS,
    )
    simulator = ExchangeSimulator(strategy=strategy, config=config)
    result = simulator.run(job.data, start_us=_us(job.start_s), end_us=_us(job.end_s))
    if job.after_s is None:
        return job, result, None
    curve = simulator.pnl_curve(result.pnl)
    split_us = curve[0][0] + int(job.after_s * 1_000_000)
    pnl_at_split = next((pnl for ts, pnl in curve if ts >= split_us), result.pnl)
    return job, result, result.pnl - pnl_at_split


def _us(seconds: float | None) -> int | None:
    return None if seconds is None else int(round(seconds * 1_000_000))


def parse_grid(sets: list[str]) -> list[Overrides]:
    """Turn ['a=1,2', 'b=x'] into every combination: [{'a': 1, 'b': 'x'}, {'a': 2, 'b': 'x'}]."""
    axes: list[list[tuple[str, object]]] = []
    for item in sets:
        name, _, values = item.partition('=')
        if not values:
            raise SystemExit(f'--set expects name=v1,v2,..., got {item!r}')
        axes.append([(name, _literal(v)) for v in values.split(',')])
    return [dict(combo) for combo in itertools.product(*axes)]


def _t_stat(r: SimulationResult) -> float:
    """PnL in units of its standard error: the Arena's noise-adjusted score, better than raw PnL for ranking."""
    return r.pnl / r.pnl_se if r.pnl_se else 0.0


def _literal(text: str) -> object:
    try:
        return ast.literal_eval(text)
    except (ValueError, SyntaxError):
        return text


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('-s', '--strategy', type=Path, nargs='+', required=True)
    parser.add_argument('-d', '--data', type=Path, nargs='+', required=True)
    parser.add_argument('--set', dest='sets', action='append', default=[], metavar='NAME=V1,V2')
    parser.add_argument('--after', type=float, default=None, metavar='SECONDS', help='also report PnL earned after this time')
    parser.add_argument('--start', type=float, default=None, metavar='SECONDS', help='strategy starts flat at this time')
    parser.add_argument('--end', type=float, default=None, metavar='SECONDS', help='stop replaying at this time')
    parser.add_argument('-j', '--jobs', type=int, default=None, help='worker processes (default: all cores)')
    args = parser.parse_args()

    jobs = [
        Job(strategy, data, overrides, args.after, args.start, args.end)
        for strategy in args.strategy
        if strategy.name != 'template_strategy.py'
        for overrides in parse_grid(args.sets)
        for data in args.data
    ]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(run_job, jobs))

    header = f'{"strategy":<20} {"data":<16} {"params":<40} {"pnl":>11} {"pnl/se":>7} {"penalty":>9} {"fills":>7} {"volume":>8} {"|inv|95":>7}'
    if args.after is not None:
        header += f' {"pnl_after":>10}'
    print(header)
    print('-' * len(header))
    totals: dict[tuple[str, str], float] = {}
    for job, r, pnl_after in results:
        params = ' '.join(f'{k}={v}' for k, v in job.overrides.items()) or '-'
        print(
            f'{job.strategy.stem:<20} {job.data.stem:<16} {params:<40} {r.pnl:>11.0f} {_t_stat(r):>7.1f} {r.breach_penalty:>9.0f} '
            f'{r.fills:>7} {r.traded_volume:>8} {r.abs_inventory_q95:>7}'
            + ('' if pnl_after is None else f' {pnl_after:>10.0f}')
        )
        key = (job.strategy.stem, params)
        totals[key] = totals.get(key, 0.0) + r.pnl

    if len(args.data) > 1:
        print('\ntotal pnl across data files, best first')
        for (strategy, params), pnl in sorted(totals.items(), key=lambda kv: -kv[1]):
            print(f'{strategy:<20} {params:<40} {pnl:>11.0f}')


if __name__ == '__main__':
    main()
