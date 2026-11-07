"""Task-scoped exact F2 parity checks; deliberately no WF or candidate ranking."""
import hashlib
import json
import time
import runpy
import tempfile
from pathlib import Path
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

L = Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first')
HERE = Path(__file__).resolve().parent
V = L / 'experiments/r2-20261107-193000z-information-first/variants'
N = Path('/home/dev/.t3/worktrees/qminers-templated/t3-3763f3de/research/r2_noflip_hi_20261107')
FIT = L / 'experiments/runs/20261107T200419379116Z-856547763c07/folds/2/fit.json'
DATA = L / 'data/round2.csv'
CFG = dict(public_depth=20, order_accept_delay_ms=5, max_position=100,
           max_potential_position=1000, position_breach_penalty_per_second=10000.)
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def replay(path, overrides):
    s = load_strategy_from_file(path)
    fit = json.loads(FIT.read_text())
    s.COEF = tuple(fit['coef'])
    s.INTERCEPT = fit['intercept']
    for k, v in overrides.items():
        setattr(s, k, v)
    started = time.monotonic()
    result = ExchangeSimulator(s, SimulationConfig(**CFG)).run(
        DATA, start_us=1800000032, end_us=2250000024)
    return dict(result=result.model_dump(mode='json'), elapsed_s=time.monotonic()-started,
                source=str(path), sha256=sha(path), overrides=overrides)
if __name__ == '__main__':
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    assert sha(DATA) == '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
    # Structural checks prove the grafts contain exactly the requested mechanisms.
    red = (HERE/'a_volred.py').read_text()
    original = (V/'tsl0_e2_vol21.py').read_text()
    red0 = red.replace('    VOL_SIDE = 2              # 0: both (baseline); 1: inventory-increasing; 2: inventory-reducing\n', '')
    red0 = red0.replace('                if self.VOL_SIDE == 0 or (self.VOL_SIDE == 1 and self.inv >= 0) or (self.VOL_SIDE == 2 and self.inv < 0):\n                    eb += self.VOL_EDGE\n                if self.VOL_SIDE == 0 or (self.VOL_SIDE == 1 and self.inv <= 0) or (self.VOL_SIDE == 2 and self.inv > 0):\n                    es += self.VOL_EDGE', '                eb += self.VOL_EDGE\n                es += self.VOL_EDGE')
    assert red0 == original
    assert (HERE/'a_noflip.py').read_text() == (N/'tsl0_noflip_hi.py').read_text().replace('    EDGE2 = 0.5', '    EDGE2 = 1.5')
    prior = json.loads((N/'verification.json').read_text())
    assert prior['exact_disabled_parity'] and prior['mechanism_threshold_pass']
    assert prior['source_sha256'] == sha(N/'tsl0_noflip_hi.py')
    module = runpy.run_path(str(N/'verify.py'))
    synthetic = module['synthetic']
    with tempfile.TemporaryDirectory(prefix='edge2-combo-') as scratch:
        synthetic.__globals__['HERE'] = Path(scratch)
        synthetic.__globals__['VAR'] = HERE/'a_noflip.py'
        synthetic_results = synthetic()
    assert synthetic_results == prior['synthetic']
    out = dict(noflip_synthetic=synthetic_results, attribution=dict(member='Dominik Huml',model='gpt-6.1-sol',effort='low'),
               backend=ExchangeSimulator.__module__, data_sha256=sha(DATA), fit=str(FIT),
               fit_sha256=sha(FIT), window_us=[1800000032,2250000024], config=CFG,
               structural_checks=True, noflip_prior_evidence=str(N/'verification.json'),
               noflip_prior_evidence_sha256=sha(N/'verification.json'), runs={})
    for label, path, overrides in [
        ('C',V/'tsl0_e2_vol21.py',{}),
        ('a_volred_disabled',HERE/'a_volred.py',{'VOL_SIDE':0}),
        ('A',V/'tsl0_e2.py',{}),
        ('a_noflip_disabled',HERE/'a_noflip.py',{'NOFLIP_HI':0})]:
        out['runs'][label] = replay(path,overrides)
        print(label, out['runs'][label]['result'], flush=True)
        (HERE/'verification.json').write_text(json.dumps(out,indent=2)+'\n')
    assert out['runs']['C']['result'] == out['runs']['a_volred_disabled']['result']
    assert out['runs']['A']['result'] == out['runs']['a_noflip_disabled']['result']
    out['exact_vol_side_zero_parity'] = True
    out['exact_noflip_zero_parity'] = True
    out['candidate_sha256'] = {p.name:sha(p) for p in (HERE/'a_volred.py',HERE/'a_noflip.py')}
    (HERE/'verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print('PASS: both full SimulationResult parity checks',flush=True)
