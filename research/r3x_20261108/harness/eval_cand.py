"""Standard R3 paired evaluation vs incumbent C006 (strategies/hybrid_mm_r3_regime_fv_dmr.py, sha 4daf1eb8... see baseline/).
Windows (warm book, fresh account, native engine): train [0,3600), validation [3600,4800), WF folds [1350+450k, +450) k=0..4.
usage:
  python3 eval_cand.py --name NAME --cand /abs/cand.py [--jobs 2] [--out /tmp/qm-paired/harness/runs]
  python3 eval_cand.py --name NAME --cand /abs/switch_off.py --parity     # must reproduce C006 exactly (val + train)
Verdict rule (fixed for all lanes): PASS = ΔH1>0 and ΔH2>0 and Δval>0 and ΔWF>=0 and folds won>=3; STRONG = PASS and t60>=2.0.
"""
import argparse, hashlib, json, math, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
H = Path(__file__).resolve().parent
SPRINT = Path(os.environ.get('QM_SPRINT', '/home/dev/.t3/worktrees/qminers-templated/r3-sprint'))  # checkout with native build + data/round3.csv
PY = SPRINT / '.venv/bin/python'
WIN = {'train': (0, 3600), 'val': (3600, 4800), **{f'f{k+1}': (1350 + 450 * k, 1800 + 450 * k) for k in range(5)}}
BASE = {'train': 341238.56, 'val': 103492.0}
def run(cand, name, w, out):
    p = out / f'{name}_{w}.json'
    sha = hashlib.sha256(Path(cand).read_bytes()).hexdigest()
    if p.exists():
        d = json.loads(p.read_text())
        if d.get('sha256') == sha: return p
    a, b = WIN[w]
    r = subprocess.run([str(PY), str(H / 'run_curve.py'), cand, str(a), str(b), str(p)], cwd=SPRINT, capture_output=True, text=True)
    if r.returncode: sys.exit(f'{name} {w} failed:\n{r.stderr[-2000:]}')
    d = json.loads(p.read_text()); d['sha256'] = sha; p.write_text(json.dumps(d)); return p
def load(p): d = json.loads(Path(p).read_text()); return {t // 1_000_000: v for t, v in d['curve']}, d['result']
def blocks(c, n):
    ks = sorted(c); out, prev = [], c[ks[0]]
    for t in range(ks[0] + n, ks[-1] + 1, n): out.append(c[t] - prev); prev = c[t]
    out.append(c[ks[-1]] - prev); return out
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--name', required=True); ap.add_argument('--cand', required=True)
    ap.add_argument('--jobs', type=int, default=2); ap.add_argument('--out', default=os.environ.get('QM_RUNS', '/tmp/qm-paired/harness/runs')); ap.add_argument('--parity', action='store_true')
    a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); cand = str(Path(a.cand).resolve())
    ws = ['val', 'train'] if a.parity else list(WIN)
    with ThreadPoolExecutor(a.jobs) as ex: paths = dict(zip(ws, ex.map(lambda w: run(cand, a.name, w, out), ws)))
    if a.parity:
        got = {w: load(paths[w])[1]['pnl'] for w in ws}
        ok = all(abs(got[w] - BASE[w]) < 1e-6 for w in ws)
        print(f'PARITY {a.name}: {"OK" if ok else "FAIL"}  ' + '  '.join(f'{w} {got[w]:.2f} (C006 {BASE[w]:.2f})' for w in ws)); sys.exit(0 if ok else 1)
    C = {w: load(paths[w]) for w in WIN}; B = {w: load(H / 'baseline' / f'C006_{w}.json') for w in WIN}
    tr, trb = C['train'], B['train']
    dH1 = (tr[0][1800] - tr[0][0]) - (trb[0][1800] - trb[0][0]); dtr = tr[1]['pnl'] - trb[1]['pnl']; dH2 = dtr - dH1
    dval = C['val'][1]['pnl'] - B['val'][1]['pnl']
    folds = [C[f'f{k}'][1]['pnl'] for k in range(1, 6)]; fb = [B[f'f{k}'][1]['pnl'] for k in range(1, 6)]
    dwf = sum(folds) - sum(fb); won = sum(x > y for x, y in zip(folds, fb))
    d60 = [x - y for w in ('train', 'val') for x, y in zip(blocks(C[w][0], 60), blocks(B[w][0], 60))]
    m = sum(d60) / len(d60); s = math.sqrt(sum((x - m) ** 2 for x in d60) / (len(d60) - 1)); t60 = m / (s / math.sqrt(len(d60))) if s else 0.0
    pen = C['train'][1]['breach_penalty'] + C['val'][1]['breach_penalty']
    ok = dH1 > 0 and dH2 > 0 and dval > 0 and dwf >= 0 and won >= 3
    verdict = ('STRONG' if t60 >= 2.0 else 'PASS') if ok else 'FAIL'
    row = dict(name=a.name, train=tr[1]['pnl'], d_train=dtr, d_h1=dH1, d_h2=dH2, val=C['val'][1]['pnl'], d_val=dval, wf=sum(folds), d_wf=dwf,
               folds_won=won, folds=folds, t60=t60, penalty_train_val=pen, verdict=verdict, sha256=hashlib.sha256(Path(cand).read_bytes()).hexdigest(), cand=cand)
    (out / f'{a.name}.summary.json').write_text(json.dumps(row, indent=1))
    print('| name | train | Δtrain | ΔH1 | ΔH2 | val | Δval | WF Σ | ΔWF | folds won | t60 (80 min) | verdict |')
    print(f'| {a.name} | {tr[1]["pnl"]:.0f} | {dtr:+.0f} | {dH1:+.0f} | {dH2:+.0f} | {C["val"][1]["pnl"]:.0f} | {dval:+.0f} | {sum(folds):.0f} | {dwf:+.0f} | {won}/5 | {t60:+.2f} | **{verdict}** |')
if __name__ == '__main__': main()
