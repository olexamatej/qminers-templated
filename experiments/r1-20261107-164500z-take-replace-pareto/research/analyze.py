"""Aggregate results.jsonl -> per-config metrics, Pareto front (profit x worst stress delta), knee, SVG.

usage: python analyze.py [--results results.jsonl] [--cfgs cfg_grid.json,...] [--svg ../pareto.svg] [--md table.md]
Profit = sum of Round 1 train windows a/b/c (r1a+r1b+r1c).
Stress deltas vs HB2-fairk ('off' = gstress TAKE_TH 0, parity-checked against baseline_hb2_fairk.py):
  old_train, old_val, old_check : cfg - off on the same dd4e00 split
  pm13, pm16                    : sum_abc cfg(take pred x k) - sum_abc off nominal (off has no takes)
  lat10, flow2                  : sum_abc cfg - sum_abc off under the same stress
Aggressiveness: takes, filled take volume and take share of traded volume, nominal a+b+c.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
STRESS = ['old_train', 'old_val', 'old_check', 'pm13', 'pm16', 'lat10', 'flow2']
if __import__('os').environ.get('PARETO_FAST') == '1':  # time-boxed run: Round 1 stresses on window c only
    STRESS = ['old_train', 'old_val', 'old_check', 'pm13_c', 'pm16_c', 'lat10_c', 'flow2_c']
G_LABEL = 'T0.85_M200_I0'


def load(results: Path, cfg_files: list[Path]):
    labels = {}
    for f in cfg_files:
        for lab, c in json.loads(f.read_text()).items():
            labels[json.dumps([c.get('strategy', 'gstress'), dict(sorted(c['params'].items()))], sort_keys=True)] = lab
    runs = {}
    for line in open(results):
        r = json.loads(line)
        if 'error' in r:
            continue
        k = json.dumps([r['strategy'], dict(sorted(r['params'].items()))], sort_keys=True)
        lab = labels.get(k)
        if lab is None:
            continue
        runs.setdefault(lab, {})[r['scen']] = r
    return runs, labels


def metrics(runs: dict) -> dict:
    off = runs['off']
    out = {}
    for lab, sc in runs.items():
        m = {'label': lab, 'params': next(iter(sc.values()))['params']}
        w = ['r1a', 'r1b', 'r1c']
        if all(x in sc for x in w):
            m['profit'] = sum(sc[x]['pnl'] for x in w)
            m['penalty'] = sum(sc[x]['breach_penalty'] for x in w)
            m['takes'] = sum(sc[x]['takes'] for x in w)
            m['take_vol'] = sum(sc[x]['take_vol'] for x in w)
            vol = sum(sc[x]['traded_volume'] for x in w)
            m['volume'] = vol
            m['take_share'] = m['take_vol'] / vol if vol else 0.0
        m['c_pnl'] = sc.get('r1c', {}).get('pnl')
        m['c_take_vol'] = sc.get('r1c', {}).get('take_vol')
        d = {}
        for s in ('old_train', 'old_val', 'old_check'):
            if s in sc and s in off:
                d[s] = sc[s]['pnl'] - off[s]['pnl']
                d[s + '_takes'] = sc[s]['takes']
        for s in ('pm13', 'pm16', 'lat10', 'flow2'):
            ks = [f'{s}_{x}' for x in 'abc']
            base = [f'r1{x}' for x in 'abc'] if s.startswith('pm') else ks
            if all(k in sc for k in ks) and all(b in off for b in base):
                d[s] = sum(sc[k]['pnl'] for k in ks) - sum(off[b]['pnl'] for b in base)
            # window-c only view for staged inspection
            bc = 'r1c' if s.startswith('pm') else f'{s}_c'
            if f'{s}_c' in sc and bc in off:
                d[s + '_c'] = sc[f'{s}_c']['pnl'] - off[bc]['pnl']
        m['delta'] = d
        if lab == 'off':
            m['worst'] = 0.0
            m['mean'] = 0.0
            m['worst_scen'] = '-'
        elif all(s in d for s in STRESS):
            vals = {s: d[s] for s in STRESS}
            m['worst_scen'] = min(vals, key=vals.get)
            m['worst'] = vals[m['worst_scen']]
            m['mean'] = sum(vals.values()) / len(vals)
        out[lab] = m
    return out


def pareto(ms: list[dict]) -> list[dict]:
    front = []
    for a in ms:
        dom = any((b['profit'] >= a['profit'] and b['worst'] >= a['worst'])
                  and (b['profit'] > a['profit'] or b['worst'] > a['worst']) for b in ms)
        if not dom:
            front.append(a)
    return sorted(front, key=lambda m: m['worst'])


def knee_geom(front: list[dict]):
    """Largest normalised distance above the chord from the safest to the most profitable front point."""
    if len(front) < 3:
        return None
    lo = max(front, key=lambda m: m['worst'])
    hi = max(front, key=lambda m: m['profit'])
    px = [m['worst'] for m in front]
    py = [m['profit'] for m in front]
    sx = (max(px) - min(px)) or 1.0
    sy = (max(py) - min(py)) or 1.0
    x1, y1 = (lo['worst'] - min(px)) / sx, (lo['profit'] - min(py)) / sy
    x2, y2 = (hi['worst'] - min(px)) / sx, (hi['profit'] - min(py)) / sy
    best, bd = None, -1.0
    for m in front:
        x, y = (m['worst'] - min(px)) / sx, (m['profit'] - min(py)) / sy
        dist = ((x2 - x1) * (y1 - y) - (x1 - x) * (y2 - y1))
        dist = abs(dist) / (((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5 or 1.0)
        if m is not lo and m is not hi and dist > bd:
            best, bd = m, dist
    return best


def knee_rule(front: list[dict], allm: dict):
    """Pre-registered: lowest take volume on the front with profit >= 0.99 G and worst >= worst(G)."""
    g = allm.get(G_LABEL)
    if not g or 'worst' not in g:
        return None
    ok = [m for m in front if m['profit'] >= 0.99 * g['profit'] and m['worst'] >= g['worst']]
    return min(ok, key=lambda m: m['take_vol']) if ok else g


def short(m: dict) -> str:
    p = m['params']
    if m['label'] == 'off':
        return 'vypnuto (HB2-fairk)'
    s = f"TH {p.get('TAKE_TH')} · MAX {p.get('TAKE_MAX', 200)} · INC {int(p.get('TAKE_TH_INC', 0))}"
    if p.get('TAKE_COOLDOWN_US', 200_000) != 200_000:
        s += f" · CD {p['TAKE_COOLDOWN_US'] // 1000} ms"
    return s


def svg(all_ms: list[dict], front: list[dict], named: dict, path: Path) -> None:
    W, H = 860, 560
    L, R, T, B = 92, 250, 56, 64
    xs = [m['worst'] for m in all_ms]
    ys = [m['profit'] for m in all_ms]
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)
    padx = (x1 - x0) * 0.06 or 1000
    pady = (y1 - y0) * 0.08 or 1000
    x0, x1, y0, y1 = x0 - padx, x1 + padx, y0 - pady, y1 + pady

    def X(v):
        return L + (v - x0) / (x1 - x0) * (W - L - R)

    def Y(v):
        return H - B - (v - y0) / (y1 - y0) * (H - T - B)

    def ticks(a, b, n=6):
        import math
        raw = (b - a) / n
        mag = 10 ** math.floor(math.log10(raw))
        step = min((s * mag for s in (1, 2, 2.5, 5, 10) if s * mag >= raw), default=raw)
        t = math.ceil(a / step) * step
        out = []
        while t <= b:
            out.append(t)
            t += step
        return out

    blue, orange = '#2a78d6', '#eb6834'
    ink, ink2, grid, surf = '#0b0b0b', '#52514e', '#e4e3df', '#fcfcfb'
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
         f'font-family="system-ui, -apple-system, Segoe UI, sans-serif" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="{surf}"/>',
         f'<text x="{L}" y="24" font-size="15" font-weight="600" fill="{ink}">Take-replace G: zisk na train × nejhorší stres vs HB2-fairk</text>',
         f'<text x="{L}" y="42" fill="{ink2}">Zisk = PnL Round 1 train a+b+c (reset na okno). Riziko = min Δ PnL vs HB2-fairk přes 7 stresů. Čára = Pareto front.</text>']
    for t in ticks(x0, x1):
        o.append(f'<line x1="{X(t):.1f}" y1="{T}" x2="{X(t):.1f}" y2="{H - B}" stroke="{grid}" stroke-width="1"/>')
        o.append(f'<text x="{X(t):.1f}" y="{H - B + 18}" text-anchor="middle" fill="{ink2}">{t / 1000:+.0f}k</text>')
    for t in ticks(y0, y1):
        o.append(f'<line x1="{L}" y1="{Y(t):.1f}" x2="{W - R}" y2="{Y(t):.1f}" stroke="{grid}" stroke-width="1"/>')
        o.append(f'<text x="{L - 8}" y="{Y(t) + 4:.1f}" text-anchor="end" fill="{ink2}">{t / 1000:.0f}k</text>')
    o.append(f'<text x="{(L + W - R) / 2:.0f}" y="{H - 20}" text-anchor="middle" fill="{ink}">nejhorší Δ PnL vs HB2-fairk přes stresy (vyšší = bezpečnější)</text>')
    o.append(f'<text transform="translate(22 {(T + H - B) / 2:.0f}) rotate(-90)" text-anchor="middle" fill="{ink}">zisk train a+b+c</text>')
    pts = ' '.join(f'{X(m["worst"]):.1f},{Y(m["profit"]):.1f}' for m in front)
    o.append(f'<polyline points="{pts}" fill="none" stroke="{ink2}" stroke-width="2" stroke-dasharray="4 3"/>')
    fl = {m['label'] for m in front}
    for m in sorted(all_ms, key=lambda m: m['label'] in fl):
        p = m['params']
        col = orange if p.get('TAKE_TH_INC', 0) else blue
        if m['label'] == 'off':
            col = ink2
        op = '1' if m['label'] in fl else '0.45'
        x, y = X(m['worst']), Y(m['profit'])
        tip = (f"{short(m)}&#10;zisk {m['profit']:,.0f}&#10;nejhorší Δ {m['worst']:,.0f} ({m['worst_scen']})&#10;"
               f"takes {m['takes']} · objem {m['take_vol']:,} · podíl {m['take_share']:.1%}").replace(',', ' ')
        if p.get('TAKE_MAX', 200) == 100:
            o.append(f'<rect x="{x - 5:.1f}" y="{y - 5:.1f}" width="10" height="10" rx="1.5" fill="{col}" fill-opacity="{op}" '
                     f'stroke="{surf}" stroke-width="2"><title>{tip}</title></rect>')
        else:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="{col}" fill-opacity="{op}" stroke="{surf}" '
                     f'stroke-width="2"><title>{tip}</title></circle>')
    for name, m in named.items():
        if m is None:
            continue
        x, y = X(m['worst']), Y(m['profit'])
        o.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x + 14:.1f}" y2="{y - 14:.1f}" stroke="{ink2}" stroke-width="1"/>')
        o.append(f'<text x="{x + 16:.1f}" y="{y - 16:.1f}" fill="{ink}" font-weight="600">{name}</text>')
    lx, ly = W - R + 24, T + 8
    leg = [('circle', blue, 'TAKE_TH_INC 0 (takes i do nové expozice)'), ('circle', orange, 'TAKE_TH_INC 9 (jen snížení / flip)'),
           ('circle', ink2, 'vypnuto = HB2-fairk'), ('circle', ink2, '● TAKE_MAX 200'), ('rect', ink2, '■ TAKE_MAX 100')]
    o.append(f'<text x="{lx}" y="{ly}" fill="{ink}" font-weight="600">Legenda</text>')
    for i, (shape, col, txt) in enumerate(leg):
        yy = ly + 22 + i * 22
        if i < 3:
            o.append(f'<circle cx="{lx + 6}" cy="{yy - 4}" r="5.5" fill="{col}"/>')
            o.append(f'<text x="{lx + 18}" y="{yy}" fill="{ink}">{txt}</text>')
        else:
            o.append(f'<text x="{lx}" y="{yy}" fill="{ink2}">{txt}</text>')
    o.append(f'<text x="{lx}" y="{ly + 22 * 7}" fill="{ink2}">plné = Pareto front,</text>')
    o.append(f'<text x="{lx}" y="{ly + 22 * 7 + 16}" fill="{ink2}">poloprůhledné = dominované</text>')
    o.append('</svg>')
    path.write_text('\n'.join(o) + '\n')


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--results', default=str(HERE / 'results.jsonl'))
    ap.add_argument('--cfgs', default=str(HERE / 'cfg_grid.json'))
    ap.add_argument('--svg', default=str(HERE.parent / 'pareto.svg'))
    ap.add_argument('--md', default=str(HERE / 'pareto_table.md'))
    ap.add_argument('--json', default=str(HERE / 'pareto_summary.json'))
    a = ap.parse_args()
    runs, _ = load(Path(a.results), [Path(x) for x in a.cfgs.split(',')])
    ms = metrics(runs)
    full = [m for m in ms.values() if 'profit' in m and 'worst' in m]
    print(f'{len(ms)} configs seen, {len(full)} complete')
    if not full:
        for m in sorted(ms.values(), key=lambda m: -(m['c_pnl'] or 0)):
            print(m['label'], m['c_pnl'], m['c_take_vol'], {k: round(v) for k, v in m['delta'].items()})
        return
    front = pareto(full)
    sel = knee_rule(front, ms)
    kg = knee_geom(front)
    rows = ['| Bod | Front | Zisk a+b+c | Δ vs G | Nejhorší Δ (scénář) | Průměr Δ | Δ old tr/val/chk | Δ pm1.3 / pm1.6 | Δ lat10 | Δ flow×2 | Takes | Objem takes | Podíl | Penalizace |',
            '| --- | :-: | ---: | ---: | --- | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |']
    g = ms.get(G_LABEL, {})
    fl = {m['label'] for m in front}
    for m in sorted(full, key=lambda m: -m['profit']):
        d = m['delta']
        rows.append(
            f"| {short(m)}{' **(G)**' if m['label'] == G_LABEL else ''}{' **G-calm**' if m['label'].startswith('Gcalm') else ''} "
            f"| {'●' if m['label'] in fl else ''} | {m['profit']:,.0f} | {m['profit'] - g.get('profit', 0):+,.0f} "
            f"| {m['worst']:+,.0f} ({m['worst_scen']}) | {m['mean']:+,.0f} "
            f"| {d.get('old_train', 0):+,.0f} / {d.get('old_val', 0):+,.0f} / {d.get('old_check', 0):+,.0f} "
            f"| {d.get('pm13', d.get('pm13_c', 0)):+,.0f} / {d.get('pm16', d.get('pm16_c', 0)):+,.0f} | {d.get('lat10', d.get('lat10_c', 0)):+,.0f} | {d.get('flow2', d.get('flow2_c', 0)):+,.0f} "
            f"| {m['takes']:,} | {m['take_vol']:,} | {m['take_share']:.1%} | {m['penalty']:,.0f} |".replace(',', ' '))
    Path(a.md).write_text('\n'.join(rows) + '\n')
    named = {'G': ms.get(G_LABEL), 'vypnuto': ms.get('off')}
    if 'Gcalm_M200' in ms and 'worst' in ms['Gcalm_M200']:
        named['G-calm'] = ms['Gcalm_M200']
    if sel is not None and sel['label'] not in (G_LABEL,):
        named['zvolený'] = sel
    svg(full, front, named, Path(a.svg))
    summary = {'front': [m['label'] for m in front], 'selected_rule': sel and sel['label'],
               'knee_geometric': kg and kg['label'], 'metrics': ms}
    Path(a.json).write_text(json.dumps(summary, indent=1, default=float) + '\n')
    print('\n'.join(rows))
    print('front:', [m['label'] for m in front])
    print('selected (pre-registered rule):', sel and sel['label'], '| geometric knee:', kg and kg['label'])


if __name__ == '__main__':
    main()
