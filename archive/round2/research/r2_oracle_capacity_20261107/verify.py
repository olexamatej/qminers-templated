"""Check measured identities/results; a lower bound is not an optimality proof."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def digest(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def verify():
    read=lambda name:json.loads((HERE/'results'/name).read_text())
    prefix=json.loads((HERE/'prefix.json').read_text());plan=read('maker-taker-oracle.json');ioc=read('ioc-oracle.json');base=read('native-baseline.json');upper=read('flat-upper-bound.json')
    assert all(x['csv_sha256']==prefix['prefix_sha256'] for x in (plan,ioc,base,upper))
    assert plan['engine']==ioc['engine_module']==base['engine_module']=='simulator._engine_native'
    for x,filename in [(plan,'max_gain.py'),(ioc,'hindsight_pnl.py'),(upper,'pnl_upper_bound.py')]:
        assert x['script_sha256']==digest(ROOT/filename),filename
    assert base['driver_sha256']==digest(HERE/'baseline.py')
    assert plan['best']['result']['inventory']==ioc['hindsight_result']['inventory']==0
    assert plan['max_gain']==plan['best']['result']['pnl']==max(i['simulator_pnl'] for i in plan['iterations'])
    assert plan['max_gain']==903223.07 and ioc['proven_feasible_pnl']==263904
    assert base['result']['pnl']==55423.52
    assert base['result']==read('reference-python-baseline.json')['result']
    for result in [plan['best']['result'],ioc['hindsight_result'],base['result']]:
        expected=result['cash']+result['inventory']*result['mark_price']-result['breach_penalty']
        assert abs(result['pnl']-expected)<1e-6
    for key,value in plan['settings'].items():assert base['config'][key]==ioc['config'][key]==value
    assert plan['max_gain']<=upper['flat_ending_pnl_upper_bound']
    assert upper['exact_simulator_maximum'] is False
    assert 'No terminal price cap proved' in (HERE/'results/unsupported-global-certificate.txt').read_text()
    output=dict(status='feasible_lower_bound_only_global_optimum_unresolved',best_feasible_pnl=plan['max_gain'],exact_maximum_pnl=None,
        certified_general_upper_bound=None,flat_ending_only_upper_bound=upper['flat_ending_pnl_upper_bound'],native_baseline_pnl=base['result']['pnl'],
        best_oracle_to_baseline=plan['max_gain']/base['result']['pnl'],events=prefix['events'],window_us=[67,3600000000],
        config=plan['settings'],attribution=dict(member='Dominik Huml',model='gpt-6.1-sol',reasoning_effort='medium'))
    return output

if __name__=='__main__':print(json.dumps(verify(),indent=2))
