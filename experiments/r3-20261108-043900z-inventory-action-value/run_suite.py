"""Register and run the four frozen policies on matched five-fold train plans."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PY = str(ROOT / '.venv/bin/python')


def cli(*args):
    p = subprocess.run([PY, 'experiment.py', *args], cwd=ROOT, capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(p.stderr + p.stdout)
    return json.loads(p.stdout)


def main():
    fit = json.loads((HERE / 'fit.json').read_text())
    assert fit['last_label_us'] < fit['model_available_us'] == 1_350_000_684
    params = {k: fit[k] for k in ('AV_MU', 'AV_SCALE', 'AV_BETA')}
    artifacts = [str((HERE / name).relative_to(ROOT)) for name in
                 ('fit.json', 'dataset.json', 'PROTOCOL.md', 'dataset.py', 'fit.py')]
    variants = [('parent', 'baseline.py', {}), ('off', 'strategy.py', {'AV_MODE': 0}),
                ('learned', 'strategy.py', {'AV_MODE': 1, **params}),
                ('reversed', 'strategy.py', {'AV_MODE': -1, **params})]
    manifest = []
    for name, source, overrides in variants:
        candidate = json.loads((HERE / 'candidate.json').read_text())
        candidate.update(candidate=HERE.name + '-' + name,
            strategy=str((HERE / source).relative_to(ROOT)), params=overrides, artifacts=artifacts)
        path = HERE / (name + '.json')
        if not path.exists():
            path.write_text(json.dumps(candidate, indent=2) + '\n')
        config = ROOT / 'experiments/configs' / (candidate['candidate'] + '.json')
        if not config.exists():
            cli('candidate', '--file', str(path))
        manifest.append({'name': name, 'config': str(config)})
    (HERE / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')

    def run(entry):
        name = entry['name']
        output = HERE / (name + '-result.json')
        if output.exists() and output.stat().st_size:
            old = json.loads(output.read_text())
            if old['outcome']['status'] == 'completed':
                print(name, old['run'], old['outcome']['metrics']['pnl'], flush=True)
                return
            raise RuntimeError(f'Preserve failed result: {output}')
        print('start', name, flush=True)
        with output.open('w') as out, (HERE / (name + '-stderr.txt')).open('w') as err:
            p = subprocess.run([PY, 'experiment.py', 'run', '--config', entry['config'],
                '--fit', 'hb25-all-trades-ols-v1', '--model-available-us', str(fit['model_available_us'])],
                cwd=ROOT, stdout=out, stderr=err,
                env={**os.environ, 'QMINERS_FOLD_JOBS': '2', 'OPENBLAS_NUM_THREADS': '1',
                     'QMINERS_NATIVE_CACHE': '/tmp/qminers-action-value-native-cache'})
        if p.returncode:
            raise RuntimeError((HERE / (name + '-stderr.txt')).read_text())
        result = json.loads(output.read_text())
        print('finish', name, result['run'], result['outcome']['status'],
              result['outcome'].get('metrics', {}).get('pnl'), flush=True)

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(run, manifest))


if __name__ == '__main__':
    main()
