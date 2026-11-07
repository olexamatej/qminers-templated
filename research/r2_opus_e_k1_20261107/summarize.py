"""Opus E: calibration choice (seed 0, lots only) and preregistered placebo verdicts. usage: summarize.py cal|test"""
import json, statistics, sys
from pathlib import Path

R = Path(__file__).resolve().parent / 'results'
TGT = {'j': {'p_s2p': 56469, 'p_vhi_red': 42325}, 'i': {'p_s2p': 75539}, 'f': {'p_vhi_red': 44901}}


def load(name, mode='wf', ks=range(1, 6)):
    rs = [R / f'{name}__{mode}{k}.json' for k in ks]
    if not all(p.exists() for p in rs):
        return None
    return [json.loads(p.read_text()) for p in rs]


def lots(rs, c):
    return sum(r['b'][c]['lots'] for r in rs)


def cal():
    out = {}
    for name in sorted(p.name.split('__')[0] for p in R.glob('cal_*__wf1.json')):
        rs = load(name)
        if rs is None:
            continue
        kind = name.split('_')[1]
        dev = {c: lots(rs, c) / t - 1 for c, t in TGT[kind].items()}
        out[name] = {'dev': dev, 'maxdev': max(abs(v) for v in dev.values()),
                     'lots': {c: lots(rs, c) for c in ('p_s2p', 'p_vhi_red', 'passive')},
                     'volume': sum(r['volume'] for r in rs)}
    for kind in 'jif':
        cand = {k: v for k, v in out.items() if k.split('_')[1] == kind}
        if cand:
            best = min(cand, key=lambda k: cand[k]['maxdev'])
            print(kind, 'best', best, round(cand[best]['maxdev'], 4))
        for k, v in sorted(cand.items()):
            print(f"  {k:16s} maxdev {v['maxdev']:+.3f} " + ' '.join(f"{c} {x:+.3f}" for c, x in v['dev'].items())
                  + f" lots {v['lots']} vol {v['volume']}")
    (R / 'calibration.json').write_text(json.dumps(out, indent=1))


def verdict(dk, deltas, thr):
    med = statistics.median(deltas)
    if dk >= max(deltas) and dk - med >= thr:
        v = 'PASS'
    elif dk <= med:
        v = 'FAIL'
    else:
        v = 'INCONCLUSIVE'
    return {'delta_cand': round(dk, 2), 'placebo_deltas': [round(x, 2) for x in deltas], 'median': round(med, 2),
            'max': round(max(deltas), 2), 'min': round(min(deltas), 2), 'cand_minus_median': round(dk - med, 2),
            'threshold': thr, 'verdict': v}


def test(frozen):
    res = {}
    base = {m: {k: json.loads((R / f'tsl0__{m}{k}.json').read_text())['pnl'] for k in ks}
            for m, ks in (('wf', range(1, 6)), ('pk', (1, 2)))}

    def dsum(name, mode, ks):
        rs = load(name, mode, ks)
        return None if rs is None else sum(r['pnl'] - base[mode][r['k']] for r in rs), rs

    for label, cand, pref, tgt, specs in (
            ('joint', 'k1', 'pj', TGT['j'], (('wf', range(1, 6), 5000), ('wf', (4, 5), 2000), ('pk', (1, 2), 3200))),
            ('imp', 'noimp', 'pi', TGT['i'], (('wf', range(1, 6), 5000),)),
            ('flip', 'noflip', 'pf', TGT['f'], (('wf', range(1, 6), 5000),))):
        for mode, ks, thr in specs:
            dk, _ = dsum(cand, mode, ks)
            ds, lot = [], {c: [] for c in tgt}
            per_fold = {k: [] for k in ks}
            for seed in range(1, 11):
                got = dsum(f'{pref}_s{seed}', mode, ks)
                if got[0] is None:
                    continue
                ds.append(got[0])
                for r in got[1]:
                    per_fold[r['k']].append(r['pnl'] - base[mode][r['k']])
                for c in tgt:
                    lot[c].append(lots(got[1], c))
            if not ds:
                continue
            key = f"{label}_{mode}_{''.join(map(str, ks))}"
            v = verdict(dk, ds, thr)
            v['n_seeds'] = len(ds)
            ck = {r['k']: r['pnl'] - base[mode][r['k']] for r in load(cand, mode, ks)}
            v['cand_fold_deltas'] = {k: round(x, 2) for k, x in ck.items()}
            v['placebo_fold_median'] = {k: round(statistics.median(x), 2) for k, x in per_fold.items()}
            v['folds_cand_gt_median'] = sum(ck[k] > statistics.median(per_fold[k]) for k in ks)
            if mode == 'wf' and len(ks) == 5:
                med = {c: statistics.median(x) for c, x in lot.items()}
                v['lots_median'] = med
                v['lots_target'] = tgt
                v['matching_valid'] = all(abs(med[c] / tgt[c] - 1) <= 0.10 for c in tgt)
                if not v['matching_valid']:
                    v['verdict'] = 'MATCHING_INVALID'
            v['frozen'] = frozen.get(label)
            res[key] = v
            print(key, json.dumps({k: v[k] for k in ('delta_cand', 'median', 'max', 'min', 'cand_minus_median',
                                                     'verdict', 'n_seeds', 'folds_cand_gt_median')}))
    (R / 'verdicts.json').write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    if sys.argv[1] == 'cal':
        cal()
    else:
        test(json.loads((R / 'frozen.json').read_text()))
