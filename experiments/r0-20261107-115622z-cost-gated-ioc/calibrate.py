"""Offline train-only QI falsification; no strategy sees these future observations."""
import argparse
import bisect
import hashlib
import importlib.util
import json
from array import array
from datetime import datetime, timezone
from pathlib import Path
import shutil
import shlex
import subprocess
import sys
import time
import tempfile

from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


strategy_module = load(HERE / 'strategy.py', 'ioc_candidate')
harness = load(ROOT / 'experiments/r0-20261107-114016z-validation-harness/harness.py', 'prefix_harness')


class TapeObserver(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.times = array('q')
        self.bids, self.asks, self.scores = array('d'), array('d'), array('d')

    def on_order_book_change(self, snapshot, trades):
        bid, bq = strategy_module.market_top(snapshot.bids)
        ask, aq = strategy_module.market_top(snapshot.asks)
        valid = bid is not None and ask is not None and bid < ask
        self.times.append(snapshot.timestamp_us)
        self.bids.append(bid if valid else float('nan'))
        self.asks.append(ask if valid else float('nan'))
        self.scores.append((bq-aq)/(bq+aq) if valid else float('nan'))

    def on_private_order_update(self, event):
        raise AssertionError('No orders permitted in the calibration observer')


def finite(value):
    return value == value


def summarize(observer, start, end):
    times, bids, asks, scores = observer.times, observer.bids, observer.asks, observer.scores
    rows = [[] for _ in range(5)]
    missing, sampled, next_sample = 0, 0, start
    for i, t in enumerate(times):
        if t < next_sample or t < start or t + 260_000 > end:
            continue
        next_sample = t + 10_000
        sampled += 1
        if not finite(scores[i]):
            missing += 1
            continue
        # Mid labels use the last public state at/before each requested instant.
        j = bisect.bisect_right(times, t+5_000)-1
        k = bisect.bisect_right(times, t+255_000)-1
        # Actions activate BEFORE market rows at equal timestamps.
        activation = bisect.bisect_left(times, t+5_000)-1
        exit_decision = bisect.bisect_left(times, t+255_000)
        if activation < 0 or exit_decision >= len(times):
            missing += 1
            continue
        exit_time = times[exit_decision]+5_000
        exit_activation = bisect.bisect_left(times, exit_time)-1
        if exit_time > end or any(not finite(bids[n]) for n in (j,k,activation,exit_decision,exit_activation)):
            missing += 1
            continue
        mid_a = (bids[j]+asks[j])/2
        mid_z = (bids[k]+asks[k])/2
        for sign in (1,-1):
            entry = asks[i] if sign == 1 else bids[i]
            actual_entry = asks[activation] if sign == 1 else bids[activation]
            fillable = sign*(actual_entry-entry) <= 0
            exit_price = bids[exit_activation] if sign == 1 else asks[exit_activation]
            exit_limit = bids[exit_decision] if sign == 1 else asks[exit_decision]
            alpha = sign*(mid_z-mid_a)
            # One-lot counterfactual market liquidation; full round-trip cost once.
            direct = sign*(exit_price-entry)
            rows[strategy_module.bucket(sign*scores[i])].append((
                alpha, direct, asks[i]-bids[i], fillable,
                times[j]-(t+5_000), times[k]-(t+255_000),
                sign*(exit_price-exit_limit) >= 0))
    result = []
    mapping = []
    for n, group in enumerate(rows):
        accepted = [x for x in group if x[3]]
        count = len(accepted)
        mean = lambda idx: sum(x[idx] for x in accepted)/count if count else None
        alpha, direct, spread = mean(0), mean(1), mean(2)
        # Calibrate conditional on limit entry fillability; all censored/unfilled counts remain.
        cell = [alpha, alpha-direct, spread, count] if count >= 100 else None
        mapping.append(cell)
        result.append(dict(bucket=n, prospective_sides=len(group), entry_fillable=count,
            entry_fill_probability=count/len(group) if group else None,
            post_latency_mid_ticks=alpha, executable_return_ticks=direct,
            paired_cost_ticks=alpha-direct if count else None, mean_spread=spread,
            positive_return_rate=sum(x[1]>0 for x in accepted)/count if count else None,
            first_exit_fill_probability=sum(x[6] for x in accepted)/count if count else None,
            mean_latency_mid_age_us=-mean(4) if count else None,
            mean_horizon_mid_age_us=-mean(5) if count else None,
            naive_zero_mid_mae=sum(abs(x[0]) for x in accepted)/count if count else None,
            fitted_mean_mid_mae=sum(abs(x[0]-alpha) for x in accepted)/count if count else None))
    strong = result[4]
    passes = strong['entry_fillable'] >= 100 and strong['executable_return_ticks'] > 0.25
    return dict(sampled_decisions=sampled, missing_or_purged_labels=missing,
        bucket_edges=[-1,-0.6,-0.2,0.2,0.6,1], buckets=result, mapping=mapping,
        pass_train_gate=passes, horizon_us=250_000, latency_us=5_000,
        purge_us=260_000, sample_spacing_us=10_000,
        interpretation='No-trade-book prospective one-lot counterfactual. Direct return uses decision entry limit and market exit at first eligible callback+5ms. Entry conditional on fillability; unfilled denominator retained. Exit retries and book impact require actual strategy replay. No profitability claim from these labels.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run_id', nargs='?', default='train-calibration-01')
    parser.add_argument('--plan', type=Path, default=HERE/'split-plan.json')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    run_id = args.run_id
    run = args.output if args.output is not None else HERE/'runs'/run_id
    run.mkdir(parents=True, exist_ok=False)
    began = time.monotonic()
    plan = json.loads(args.plan.read_text())
    window = plan['windows']['train']
    data = Path(plan['data']['path'])
    if harness.sha(data) != plan['data']['csv_sha256']:
        raise ValueError('Input identity differs from preregistered plan')
    log_root = ROOT/'logs'/HERE.name
    log_root.mkdir(parents=True, exist_ok=True)
    logs = Path(tempfile.mkdtemp(prefix=run.name+'-', dir=log_root))
    prefix = logs/'train.csv'
    info = harness.prefix(data, window['end_us'], prefix)
    shutil.copyfile(args.plan, run/'split-plan.json')
    for name in ('strategy.py','calibrate.py'):
        shutil.copyfile(HERE/name, run/name)
    provenance = dict(utc=datetime.now(timezone.utc).isoformat(),
        commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        source_sha256={p.name:harness.sha(p) for p in (run/'strategy.py',run/'calibrate.py')},
        data=plan['data'],prefix=info,window=window,
        settings=harness.SETTINGS,lock_sha256=harness.sha(ROOT/'uv.lock'),python=sys.version,
        engine_sha256=harness.sha(ROOT/'simulator/simulator.py'),
        harness_sha256=harness.sha(Path(harness.__file__)),
        source_references={str(p):harness.sha(p) for p in (
            ROOT/'docs/deep-research-report.md', ROOT/'docs/gemini-strat.md')},
        parameters='registered README protocol; no threshold sweep',
        command=[sys.executable,str(HERE/'calibrate.py'),run_id,'--plan',str(args.plan),'--output',str(run)])
    harness.dump(run/'provenance.json',provenance)
    (run/'command.txt').write_text(shlex.join(provenance['command'])+'\n')
    (run/'provenance.md').write_text('Train-only observer replay; exact hashes/settings/parameters in provenance.json. Source snapshot preserved before execution.\n')
    try:
        observer = TapeObserver()
        engine = ExchangeSimulator(observer,SimulationConfig(**harness.SETTINGS))
        result = engine.run(prefix)
        assert (result.pnl,result.inventory,result.traded_volume)==(0,0,0)
        summary = summarize(observer,window['start_us'],window['end_us'])
        summary['no_trade_result'] = result.model_dump(mode='json')
        summary['elapsed_s'] = time.monotonic()-began
        harness.dump(run/'calibration.json',summary)
        # Embed only frozen numeric cells in standalone candidate. Disabled on failed train gate.
        source = (HERE/'strategy.py').read_text()
        source = source.replace('self.enabled = False',f'self.enabled = {summary["pass_train_gate"]}')
        source = source.replace('self.mapping = (None, None, None, None, None)',
                                'self.mapping = '+repr(tuple(tuple(x) if x else None for x in summary['mapping'])))
        (run/'frozen_strategy.py').write_text(source)
        (run/'exit-code.txt').write_text('0\n')
        print(json.dumps(summary,indent=2))
    except Exception as error:
        (run/'exit-code.txt').write_text('1\n')
        (run/'error.txt').write_text(repr(error)+'\n')
        raise


if __name__ == '__main__':
    main()
