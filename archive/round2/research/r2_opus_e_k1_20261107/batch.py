"""Run jobs (name, params, mode, k) as separate processes; launch only while total qminers python procs < CAP."""
import json, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
L = '/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first'
CAP = 12


def heavy():
    out = subprocess.run(['ps', '-eo', 'stat=,args='], capture_output=True, text=True).stdout
    return sum(1 for ln in out.splitlines() if '/.venv/bin/python' in ln and 'qminers-templated' in ln
               and ln.lstrip()[0] in 'RD')


def run(jobs, cap=CAP, mine_max=10):
    env = {'PYTHONPATH': L, 'PYTHONDONTWRITEBYTECODE': '1', 'PATH': '/usr/bin:/bin'}
    procs = []
    todo = [j for j in jobs if not (HERE / 'results' / f"{j[0]}__{j[2]}{j[3]}.json").exists()]
    while todo or procs:
        procs = [p for p in procs if p.poll() is None]
        if todo and len(procs) < mine_max and heavy() < cap:
            name, params, mode, k = todo.pop(0)
            out = HERE / 'results' / f'{name}__{mode}{k}.json'
            log = open(HERE / 'results' / f'{name}__{mode}{k}.log', 'w')
            procs.append(subprocess.Popen([f'{L}/.venv/bin/python', str(HERE / 'run.py'), json.dumps(params), mode,
                                           str(k), str(out)], cwd=L, env=env, stdout=log, stderr=subprocess.STDOUT))
            time.sleep(0.3)
        else:
            time.sleep(0.5)


if __name__ == '__main__':
    jobs = [tuple(j) for j in json.loads(Path(sys.argv[1]).read_text())]
    run(jobs, mine_max=int(sys.argv[2]) if len(sys.argv) > 2 else 10)
