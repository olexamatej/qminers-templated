"""R4 hill-climb harness: constant-override variants of a base strategy, throttled full-tape runs,
paired measurement against a reference run.

  hc.py make NAME [--base PATH] K=V [K=V ...]   write hc/v/NAME.py (class constants replaced)
  hc.py run NAME [NAME ...] [--tape r4|r3]       full-tape replay(s), global flock slots
  hc.py measure NAME [NAME ...] [--tape r4|r3] [--ref REF]
  hc.py try NAME K=V ... [--base PATH] [--r3]    make + run + measure in one go
  hc.py table [--tape r4] [--ref REF]            all measured variants, best first
  hc.py batch SPEC [--tape r4] [--base PATH]     SPEC lines 'NAME K=V ...' (NAME alone = existing hc/v/NAME.py);
                                                 make all, run concurrently, measure each as it finishes

Reference runs live in hc/runs/<tape>/<REF>/ (default REF = baseline). Every number comes from the
simulator's pnl.csv / result.json; nothing is extrapolated.

Decision rule (pre-registered, lead Opus):
  PASS  dPnL > 0, paired t >= 2.5 (60 s blocks), both halves > 0, top block < 50 % of dPnL,
        dPenalty < 1000, CPU-time ratio < 1.2 (simulator process CPU, load-independent)
  LEAN  dPnL > 0, t >= 1.5, both halves > 0
  FAIL  otherwise
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HC = ROOT / 'hc'
PY = os.environ.get('HC_PYTHON', '/home/dev/projects/personal/qminers-templated/.venv/bin/python')
TAPES = {
    'r4': ROOT / 'data' / 'round4_public.csv',
    'r3': Path('/home/dev/projects/personal/qminers-templated/data/snapshots/'
               '1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15.csv'),
}
SLOTS = Path(os.environ.get('HC_SLOTS', '/tmp/r4hc-slots'))
CAP = int(os.environ.get('HC_CAP', '10'))
BASE = ROOT / 'strategies' / 'baseline.py'
BLOCK_S = 60.0


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make(name: str, overrides: list[str], base: Path = BASE) -> Path:
    src = base.read_text()
    applied = {}
    for item in overrides:
        key, _, value = item.partition('=')
        key, value = key.strip(), value.strip()
        if not key or not value:
            raise SystemExit(f'bad override {item!r}; use K=V')
        pat = re.compile(rf'^(    {re.escape(key)}\s*=\s*)([^#\n]*?)(\s*(#.*)?)$', re.M)
        hits = pat.findall(src)
        if len(hits) != 1:
            raise SystemExit(f'{key}: expected exactly one class constant in {base}, found {len(hits)}')
        compile(value, '<override>', 'eval')
        src = pat.sub(lambda m: m.group(1) + value + m.group(3), src)
        applied[key] = value
    out = HC / 'v' / f'{name}.py'
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists() and out.read_text() != src:
        raise SystemExit(f'{out} exists with different content; pick a new NAME')
    out.write_text(src)
    (HC / 'v' / f'{name}.json').write_text(json.dumps(
        {'base': str(base), 'base_sha256': sha(base), 'overrides': applied, 'sha256': sha(out)}, indent=1))
    return out


def run_dir(name: str, tape: str) -> Path:
    return HC / 'runs' / tape / name


def run_one(name: str, tape: str) -> str:
    out = run_dir(name, tape)
    if (out / 'result.json').exists() and (out / 'pnl.csv').exists():
        return f'cached {tape}/{name}'
    strat = HC / 'v' / f'{name}.py'
    if not strat.exists():
        raise SystemExit(f'missing {strat}; run make first')
    SLOTS.mkdir(parents=True, exist_ok=True)
    while True:
        for i in range(CAP):
            fh = open(SLOTS / str(i), 'w')
            try:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                fh.close()
                continue
            try:
                if out.exists():
                    for p in sorted(out.rglob('*'), reverse=True):
                        p.unlink() if p.is_file() else p.rmdir()
                out.mkdir(parents=True, exist_ok=True)
                t0 = time.time()
                with open(out / 'stderr.txt', 'w') as err:
                    proc = subprocess.Popen(
                        [PY, '-m', 'simulator.main', '--strategy', str(strat), '--backtest', str(TAPES[tape]),
                         '--log-dir', str(out), '--no-logs'],
                        cwd=ROOT, stdout=subprocess.DEVNULL, stderr=err)
                    _, status, ru = os.wait4(proc.pid, 0)
                    proc.returncode = os.waitstatus_to_exitcode(status)
                wall = time.time() - t0
                cpu = ru.ru_utime + ru.ru_stime
                (out / 'wall.json').write_text(json.dumps({'wall_s': wall, 'cpu_s': cpu, 'slot': i, 'exit': proc.returncode}))
                if proc.returncode != 0:
                    return f'FAILED {tape}/{name} exit {proc.returncode}: {(out / "stderr.txt").read_text()[-400:]}'
                return f'done {tape}/{name} wall {wall:.0f}s cpu {cpu:.0f}s slot {i}'
            finally:
                fh.close()
        time.sleep(2)


def load_curve(name: str, tape: str):
    d = run_dir(name, tape)
    ts, ps = [], []
    with open(d / 'pnl.csv') as f:
        next(f)
        for line in f:
            t, p = line.split(',')
            ts.append(float(t))
            ps.append(float(p))
    res = json.loads((d / 'result.json').read_text())
    # CPU seconds of the simulator process (load-independent); None for runs recorded before CPU timing
    cpu = json.loads((d / 'wall.json').read_text()).get('cpu_s') if (d / 'wall.json').exists() else None
    return ts, ps, res, cpu


def at(ts, ps, t):
    """PnL at the last grid point <= t (pnl.csv is a 1 s grid plus the final event)."""
    lo, hi = 0, len(ts) - 1
    if t >= ts[-1]:
        return ps[-1]
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if ts[mid] <= t:
            lo = mid
        else:
            hi = mid - 1
    return ps[lo]


def measure(name: str, tape: str = 'r4', ref: str = 'baseline') -> dict:
    tv, pv, rv, wv = load_curve(name, tape)
    tb, pb, rb, wb = load_curve(ref, tape)
    end = max(tv[-1], tb[-1])
    edges = [k * BLOCK_S for k in range(int(end // BLOCK_S) + 1)] + [end + 1]
    blocks = []
    for a, b in zip(edges[:-1], edges[1:]):
        dv = at(tv, pv, b) - at(tv, pv, a)
        db = at(tb, pb, b) - at(tb, pb, a)
        blocks.append(dv - db)
    n = len(blocks)
    total = pv[-1] - pb[-1]
    mean = sum(blocks) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in blocks) / (n - 1)) if n > 1 else 0.0
    se = sd * math.sqrt(n)
    t = total / se if se > 0 else (math.inf if total > 0 else 0.0)
    half = end / 2
    h1 = (at(tv, pv, half) - at(tb, pb, half))
    h2 = total - h1
    segs = []
    for k in range(5):
        a, b = end * k / 5, end * (k + 1) / 5 if k < 4 else end + 1
        segs.append(round((at(tv, pv, b) - at(tv, pv, a)) - (at(tb, pb, b) - at(tb, pb, a))))
    top = max(blocks) / total if total > 0 else None
    dpen = rv['breach_penalty'] - rb['breach_penalty']
    wall_ratio = (wv / wb) if (wv and wb) else None
    if total > 0 and t >= 2.5 and h1 > 0 and h2 > 0 and (top or 0) < 0.5 and dpen < 1000 and (wall_ratio or 1) < 1.2:
        verdict = 'PASS'
    elif total > 0 and t >= 1.5 and h1 > 0 and h2 > 0:
        verdict = 'LEAN'
    else:
        verdict = 'FAIL'
    spec_path = HC / 'v' / f'{name}.json'
    spec = json.loads(spec_path.read_text()) if spec_path.exists() else {}
    row = {
        'name': name, 'tape': tape, 'ref': ref, 'pnl': round(pv[-1], 2), 'ref_pnl': round(pb[-1], 2),
        'd': round(total, 2), 'd_pct': round(100 * total / abs(pb[-1]), 3), 't': round(t, 2), 'se': round(se),
        'h1': round(h1), 'h2': round(h2), 'segs': segs, 'segs_pos': sum(s > 0 for s in segs),
        'top_block_share': None if top is None else round(top, 3),
        'd_penalty': round(dpen, 1), 'd_fills': rv['fills'] - rb['fills'],
        'cpu_s': None if wv is None else round(wv), 'cpu_ratio': None if wall_ratio is None else round(wall_ratio, 2),
        'verdict': verdict, 'overrides': spec.get('overrides'), 'base': spec.get('base'),
        'measured_at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
    }
    with open(HC / 'results.jsonl', 'a') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.write(json.dumps(row) + '\n')
    return row


def fmt(r: dict) -> str:
    return (f"{r['verdict']:4} {r['name']:<34} {r['tape']} d={r['d']:>+10,.0f} ({r['d_pct']:+.2f}%) t={r['t']:+.2f} "
            f"h1={r['h1']:+,} h2={r['h2']:+,} segs+={r['segs_pos']}/5 top={r['top_block_share']} "
            f"dpen={r['d_penalty']:+.0f} dfills={r['d_fills']:+} cpu={r.get('cpu_s', r.get('wall_s'))}s x{r.get('cpu_ratio', r.get('wall_ratio'))} {r['overrides']}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    m = sub.add_parser('make'); m.add_argument('name'); m.add_argument('kv', nargs='*'); m.add_argument('--base', type=Path, default=BASE)
    r = sub.add_parser('run'); r.add_argument('names', nargs='+'); r.add_argument('--tape', default='r4', choices=TAPES)
    me = sub.add_parser('measure'); me.add_argument('names', nargs='+'); me.add_argument('--tape', default='r4', choices=TAPES); me.add_argument('--ref', default='baseline')
    tr = sub.add_parser('try'); tr.add_argument('name'); tr.add_argument('kv', nargs='*'); tr.add_argument('--base', type=Path, default=BASE); tr.add_argument('--r3', action='store_true'); tr.add_argument('--ref', default='baseline')
    ba = sub.add_parser('batch'); ba.add_argument('spec', type=Path); ba.add_argument('--tape', default='r4', choices=TAPES); ba.add_argument('--base', type=Path, default=BASE); ba.add_argument('--ref', default='baseline')
    tb = sub.add_parser('table'); tb.add_argument('--tape', default='r4'); tb.add_argument('--ref', default='baseline')
    a = ap.parse_args()
    if a.cmd == 'make':
        print(make(a.name, a.kv, a.base))
    elif a.cmd == 'run':
        with ThreadPoolExecutor(max_workers=len(a.names)) as ex:
            for msg in ex.map(lambda n: run_one(n, a.tape), a.names):
                print(msg, flush=True)
    elif a.cmd == 'measure':
        for n in a.names:
            print(fmt(measure(n, a.tape, a.ref)), flush=True)
    elif a.cmd == 'try':
        make(a.name, a.kv, a.base)
        tapes = ['r4', 'r3'] if a.r3 else ['r4']
        with ThreadPoolExecutor(max_workers=len(tapes)) as ex:
            for msg in ex.map(lambda tp: run_one(a.name, tp), tapes):
                print(msg, flush=True)
        for tp in tapes:
            print(fmt(measure(a.name, tp, a.ref)), flush=True)
    elif a.cmd == 'batch':
        jobs = []
        for line in a.spec.read_text().splitlines():
            parts = line.split('#')[0].split()
            if not parts:
                continue
            if len(parts) > 1 or not (HC / 'v' / f'{parts[0]}.py').exists():
                make(parts[0], parts[1:], a.base)
            jobs.append(parts[0])

        def go(n):
            msg = run_one(n, a.tape)
            if msg.startswith('FAILED'):
                return msg
            return fmt(measure(n, a.tape, a.ref))
        from concurrent.futures import as_completed
        with ThreadPoolExecutor(max_workers=len(jobs)) as ex:
            futs = {ex.submit(go, n): n for n in jobs}
            for fut in as_completed(futs):
                try:
                    print(fut.result(), flush=True)
                except BaseException as exc:  # keep the batch alive; report the variant
                    print(f'ERROR {futs[fut]}: {exc!r}', flush=True)
    elif a.cmd == 'table':
        rows = {}
        p = HC / 'results.jsonl'
        if p.exists():
            for line in p.read_text().splitlines():
                rr = json.loads(line)
                if rr['tape'] == a.tape and rr['ref'] == a.ref:
                    rows[rr['name']] = rr
        for rr in sorted(rows.values(), key=lambda x: -x['d']):
            print(fmt(rr))


if __name__ == '__main__':
    main()
