"""Publish all predeclared upload bytes and immutable candidate recipes before measuring."""
import itertools
import json
from pathlib import Path
import re

from experiment_tools.store import Store

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
ID = HERE.name
DATASET = '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'


def main():
    store = Store(ROOT)
    store.add_hypothesis(dict(id=ID, revision=1,
        claim='Directional path efficiency improves inventory allocation over the IOC-all HB5-R2 baseline.',
        rationale='Persistent midpoint movement may make counter-move inventory toxic; symmetric controls isolate generic risk reduction.',
        success_criterion='PnL >= max(1.05*baseline,baseline+1000), >=3 paired wins, >=4 positive folds, penalty<=baseline+500, max fold DD<=1.10*baseline.'))
    source = (HERE / 'strategy.py').read_text()
    uploads = HERE / 'uploads'
    uploads.mkdir()
    configs = [('original', 'controls/original.py', {}), ('reference', 'controls/reference.py', {}),
               ('ioc-all', 'controls/ioc-all.py', {}), ('parity', 'strategy.py', {}),
               ('accounting', None, {'REGIME_MODE': 3})]
    for window, move, eff, fraction in itertools.product((1,3,10,30), (1,2,4), (.2,.5), (0,.25,.5)):
        name = f'dir-w{window}-m{move}-e{int(eff*100)}-f{int(fraction*100)}'
        configs.append((name, None, dict(REGIME_MODE=1, REGIME_WINDOW_US=window*1_000_000,
                                        REGIME_MOVE=float(move), REGIME_EFF=eff, REGIME_FRACTION=fraction)))
    for window, move in itertools.product((1,3,10,30), (1,2,4)):
        configs.append((f'sym-w{window}-m{move}', None,
                        dict(REGIME_MODE=2, REGIME_WINDOW_US=window*1_000_000, REGIME_MOVE=float(move),
                             REGIME_EFF=.2, REGIME_FRACTION=.25)))
    manifest = []
    for name, filename, params in configs:
        if filename is None:
            changed = source
            for key, value in params.items():
                changed, count = re.subn(rf'(?m)^    {key} = [^\n]+$', f'    {key} = {value!r}', changed)
                assert count == 1, key
            filename = f'uploads/{name}.py'
            (HERE / filename).write_text(changed)
        path = (HERE / filename).relative_to(ROOT).as_posix()
        candidate = store.add_candidate(dict(candidate=f'{ID}-{name}', hypothesis_revision=f'{ID}-r1',
                                             dataset=DATASET, strategy=path))
        manifest.append(dict(name=name, params=params, candidate=candidate.candidate,
                             strategy=path, sha256=candidate.source_sha256[path]))
    assert len(manifest) == 89
    (HERE / 'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print('Registered', len(manifest), 'unique configurations')

if __name__ == '__main__':
    main()
