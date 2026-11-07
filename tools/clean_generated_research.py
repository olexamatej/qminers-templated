"""Prune only ignored, rebuildable outputs of completed captured research runs.

Dry-run by default. Full logs, data, fit receipts and captured native binaries
are never selected. --apply removes exactly the printed generated targets.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess


def candidates(root):
    root = Path(root).resolve()
    tracked = set(subprocess.check_output(['git','-C',str(root),'ls-files'],text=True).splitlines())
    selected = []
    requests = []
    protected = set()
    for path in sorted((root/'experiments/runs').glob('*/request.json')):
        if any(p.is_symlink() for p in (path,*path.parents) if p.is_relative_to(root)):
            continue
        request = json.loads(path.read_text())
        protected.update(request['candidate']['source_sha256'])
        requests.append((path,request))
    for path in (root/'experiments/configs').glob('*.json'):
        if path.is_symlink():
            continue
        protected.update(json.loads(path.read_text()).get('source_sha256',{}))

    def add(path, reason, captured=()):
        relative = path.relative_to(root).as_posix()
        if not path.exists() or path.is_symlink():
            return
        if any(p.is_symlink() for p in path.parents if p != root and p.is_relative_to(root)):
            return
        files = list(path.rglob('*')) if path.is_dir() else [path]
        files = [p for p in files if p.is_file()]
        if path.is_dir() and any(p.is_symlink() for p in path.rglob('*')):
            return
        if any(p.relative_to(root).as_posix() in tracked for p in files):
            return
        if any(name == relative or name.startswith(relative+'/') for name in (*captured,*protected)):
            return
        ignored = subprocess.run(['git','-C',str(root),'check-ignore','--quiet','--no-index','--',relative])
        if ignored.returncode != 0:
            return
        selected.append({'path':relative,'reason':reason,'bytes':sum(p.stat().st_size for p in files),
                         'files':len(files)})

    for request_path,request in requests:
        # Do not open final/test outcomes, even for housekeeping.
        if request.get('final') or request.get('segment',{}).get('name')=='test':
            continue
        manifest=request['candidate']['source_sha256']
        if ('build_native.py' not in manifest
                and request.get('evaluation',{}).get('protocol')!='expanding-walk-forward-v1'):
            continue
        outcome = request_path.parent/'outcome.json'
        if not outcome.is_file() or outcome.is_symlink():
            continue
        result = json.loads(outcome.read_text())
        if result.get('status')!='completed':
            continue
        source = request_path.parent/'source'
        captured = {str((source/name).relative_to(root)) for name in request['candidate']['source_sha256']}

        def intact(name):
            path=source/name
            expected=request['candidate']['source_sha256'].get(name)
            return (expected is not None and path.is_file() and not path.is_symlink()
                    and hashlib.sha256(path.read_bytes()).hexdigest()==expected)

        if not all(intact(name) for name in manifest):
            continue
        if intact('build_native.py'):
            add(source/'build','captured build_native.py regenerates compiler outputs',captured)
            for binary in (source/'simulator').glob('*'):
                if binary.suffix in ('.so','.pyd'):
                    add(binary,'generated native extension, not a captured input',captured)
        if request.get('evaluation',{}).get('protocol')=='expanding-walk-forward-v1':
            cache = root/'logs/experiments'/request_path.parent.name/'training'
            expected = {'market.npy','features.npy','labels.npz','extraction.json'}
            count=result.get('planned_folds',0)
            fits=list((request_path.parent/'folds').glob('*/fit.json'))
            if (count>0 and result.get('completed_folds')==count and len(fits)==count
                    and intact('experiment_tools/hb25.py')
                    and cache.is_dir() and {p.name for p in cache.iterdir()} <= expected):
                # The complete run retains code/data identities and per-fold fitted coefficients.
                add(cache,'walk-forward feature cache; regenerate from frozen source and registered data')
    return selected


def clean(root, *, apply=False):
    root = Path(root).resolve()
    targets = candidates(root)
    if apply:
        # Re-check the allowlist immediately before removing each generated target.
        for target in targets:
            if target not in candidates(root):
                raise ValueError('Cleanup target changed during inspection: '+target['path'])
            path = root/target['path']
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()
    return {'applied':apply,'bytes':sum(t['bytes'] for t in targets),
            'files':sum(t['files'] for t in targets),'targets':targets}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument('--apply',action='store_true')
    args=parser.parse_args()
    print(json.dumps(clean(args.root,apply=args.apply),indent=2))


if __name__=='__main__':
    main()
