"""Immutable CLI runs via validated plan01; independent diagnostic replay for IOC."""
import argparse
import json
from pathlib import Path
import shutil

from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig
from calibrate import HERE, ROOT, harness, load


def measure(plan, window, source, baseline=None):
    run = harness.run(plan,window,source,HERE/'runs',baseline=baseline)
    status=json.loads((run/'status.json').read_text())
    if status['exit_code'] != 0:
        raise RuntimeError(f'CLI failed; see {run}')
    provenance=json.loads((run/'provenance.json').read_text())
    logs=Path(provenance['logs'])
    strategy=load_strategy_from_file(run/'strategy.py')
    engine=ExchangeSimulator(strategy,SimulationConfig(**harness.SETTINGS))
    diagnostic=load(HERE/'diagnostics.py','ioc_diagnostics').Diagnostics(strategy,engine)
    result=engine.run(logs/'prefix.csv')
    assert result.model_dump(mode='json')==json.loads((run/'result.json').read_text())
    summary=diagnostic.finish(result)
    summary['cli_result_parity']=True
    harness.dump(run/'ioc-diagnostics.json',summary)
    for name in ('measure.py','diagnostics.py'):
        shutil.copyfile(HERE/name,run/name)
    provenance['ioc_diagnostics_sha256']=harness.sha(HERE/'diagnostics.py')
    harness.dump(run/'provenance.json',provenance)
    return run


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['smoke','train','validation'])
    parser.add_argument('--calibration',default='train-calibration-01')
    args=parser.parse_args()
    if args.mode=='smoke':
        fixture=HERE/'fixtures'/'round-trip.csv'
        fixture.parent.mkdir(exist_ok=True)
        tape='Time,Operation,OrderId,Side,Volume,Price,Lifespan\n0,Insert,b,B,20,100,G\n0.001,Insert,a,A,1,102,G\n0.010,Cancel,x,,,,\n0.100,Cancel,x,,,,\n0.300,Cancel,x,,,,\n'
        if fixture.exists() and fixture.read_text()!=tape:
            raise ValueError('Existing fixture differs')
        fixture.write_text(tape)
        plan_path=HERE/'synthetic-plan.json'
        plan=dict(data=harness.manifest(fixture,'authored synthetic round trip','playground'),
            windows={'smoke':dict(start_us=0,end_us=300000,reserved=False)},endpoint=harness.ENDPOINT)
        if plan_path.exists() and json.loads(plan_path.read_text())!=plan:
            raise ValueError('Existing synthetic plan differs')
        harness.dump(plan_path,plan)
        source=(HERE/'strategy.py').read_text().replace('self.enabled = False','self.enabled = True')
        source=source.replace('self.mapping = (None, None, None, None, None)',
            'self.mapping = (None, None, None, None, (10, 0, 2, 100))')
        candidate=HERE/'synthetic_strategy.py'
        candidate.write_text(source)
        windows=['smoke']
    else:
        plan_path=HERE/'split-plan.json'
        calibration=HERE/'runs'/args.calibration
        summary=json.loads((calibration/'calibration.json').read_text())
        if args.mode=='validation' and not summary['pass_train_gate']:
            raise ValueError('Train gate failed: preregistration forbids validation tuning')
        candidate=calibration/'frozen_strategy.py'
        windows=['train'] if args.mode=='train' else ['validation1','validation2']
    output=[]
    for window in windows:
        baseline=measure(plan_path,window,HERE/'strategy.py')
        run=measure(plan_path,window,candidate,str(baseline))
        comparison=harness.compare(baseline,run)
        output.append(dict(window=window,baseline=str(baseline),candidate=str(run),comparison=comparison))
        print(json.dumps(output[-1],indent=2))
    # Each pair retains its own comparison, never a single mutable summary.
    for pair in output:
        harness.dump(Path(pair['candidate'])/'comparison.json',pair)


if __name__=='__main__':
    main()
