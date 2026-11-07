"""Build Stage 0 + Stage 1A/1B/1C config manifest for the remote HTTP runner."""
import json
from pathlib import Path
import numpy as np

ROOT = Path('experiments/r2-20261107-213100z-ifj-reload-and-mbo-v2')
LUFY_BASE = 'experiments/r2-20261107-205200z-insert-fair-jump-mm/strategy.py'


def fit_subset_on_npz(npz_path: Path, active_names: list[str], lat_ms: float = 5.0, H: float = 0.5, l2: float = 200.0):
    z = np.load(npz_path)
    rec = z['rec']
    mids = z['mid']
    names = list(z['names'])[5:]
    t = rec[:, 0]
    X = rec[:, 5:]
    mt, mv = mids[:, 0], mids[:, 1]
    k0 = np.searchsorted(mt, t + lat_ms * 1000.0, side='right') - 1
    m0 = mv[np.clip(k0, 0, len(mv) - 1)] if lat_ms > 0 else rec[:, 1]
    k1 = np.searchsorted(mt, t + H * 1e6, side='right') - 1
    y = mv[np.clip(k1, 0, len(mv) - 1)] - m0
    mask = (t >= 60e6) & (t + H * 1e6 < 1350e6)

    cols = [names.index(nm) for nm in active_names]
    Xm = X[mask][:, cols]
    ym = y[mask]
    p = len(cols)
    A = np.column_stack([Xm, np.ones(len(Xm))])
    G = A.T @ A
    if l2 > 0:
        reg = np.eye(p + 1) * l2
        reg[-1, -1] = 0.0
        G = G + reg
    beta = np.linalg.solve(G, A.T @ ym)
    full_coef = [0.0] * len(names)
    for idx, val in zip(cols, beta[:-1]):
        full_coef[idx] = round(float(val), 6)
    return tuple(full_coef), round(float(beta[-1]), 6)


def main():
    v1_fit = json.loads((ROOT / 'results' / 'fit_v1_1350.json').read_text())
    v2_fit = json.loads((ROOT / 'results' / 'fit_v2_1350.json').read_text())

    cfgs = []

    def add(name, params, base=None):
        entry = {'name': name, 'params': params}
        if base:
            entry['base'] = base
        cfgs.append(entry)

    # ---- Stage 0: Parity controls (4)
    add('s0_lufy_submit', {}, base=LUFY_BASE)
    add('s0_lufy_slip15', {'TAKE_SLIP_TH': 1.5}, base=LUFY_BASE)
    add('s0_v2_submit', {})
    add('s0_v2_slip15', {'TAKE_SLIP_TH': 1.5})

    B = {'TAKE_SLIP_TH': 1.5}

    # ---- Stage 1A: Forecast-conditioned inventory reload (28)
    for pmax in (-0.30, -0.15, 0.0, 0.15, 0.30):
        add(f'a1_vgp_{pmax:+.2f}', {**B, 'VG_RED_PMAX': pmax})
    add('a1_vgp_0.00_e0.0', {**B, 'VG_RED_PMAX': 0.0, 'VG_RED_EDGE': 0.0})
    add('a1_vgp_-0.10_e0.0', {**B, 'VG_RED_PMAX': -0.10, 'VG_RED_EDGE': 0.0})
    add('a1_vgp_0.00_e0.25', {**B, 'VG_RED_PMAX': 0.0, 'VG_RED_EDGE': 0.25})

    add('a2_imp_m50_p0.00_e0.0', {**B, 'IMP_RED': 1, 'IMP_RED_MIN': 50, 'IMP_RED_PMAX': 0.0, 'EDGE_RED': 0.0, 'EDGE_RED_PMAX': 0.0})
    add('a2_imp_m50_p-0.15_e0.0', {**B, 'IMP_RED': 1, 'IMP_RED_MIN': 50, 'IMP_RED_PMAX': -0.15, 'EDGE_RED': 0.0, 'EDGE_RED_PMAX': -0.15})
    add('a2_imp_m50_p0.15_e0.0', {**B, 'IMP_RED': 1, 'IMP_RED_MIN': 50, 'IMP_RED_PMAX': 0.15, 'EDGE_RED': 0.0, 'EDGE_RED_PMAX': 0.15})
    add('a2_imp_m25_p0.00_e0.0', {**B, 'IMP_RED': 1, 'IMP_RED_MIN': 25, 'IMP_RED_PMAX': 0.0, 'EDGE_RED': 0.0, 'EDGE_RED_PMAX': 0.0})
    add('a2_imp_m75_p0.00_e0.0', {**B, 'IMP_RED': 1, 'IMP_RED_MIN': 75, 'IMP_RED_PMAX': 0.0, 'EDGE_RED': 0.0, 'EDGE_RED_PMAX': 0.0})
    add('a2_imp_m50_p0.00_e0.2', {**B, 'IMP_RED': 1, 'IMP_RED_MIN': 50, 'IMP_RED_PMAX': 0.0, 'EDGE_RED': 0.2, 'EDGE_RED_PMAX': 0.0})
    add('a2_imp_m50_p0.00_noro', {**B, 'IMP_RED': 1, 'IMP_RED_MIN': 50, 'IMP_RED_PMAX': 0.0, 'EDGE_RED': 0.0, 'EDGE_RED_PMAX': 0.0, 'IMP_RED_RO': 0})
    add('a2_ered_0.00_p0.00', {**B, 'EDGE_RED': 0.0, 'EDGE_RED_PMAX': 0.0})
    add('a2_ered_-0.15_p-0.10', {**B, 'EDGE_RED': -0.15, 'EDGE_RED_PMAX': -0.10})

    for tr in (0.15, 0.05, -0.05, -0.15, -0.25):
        add(f'a3_tred_{tr:+.2f}_cap', {**B, 'TAKE_RED_CAP': 1, 'TAKE_TH_RED': tr, 'TAKE_RED_MIN': 50})
    add('a3_tred_0.00_sp1', {**B, 'TAKE_RED_CAP': 1, 'TAKE_TH_RED': 0.0, 'TAKE_RED_MIN': 50, 'TAKE_RED_MAXSP': 1})
    add('a3_tred_-0.15_sp1', {**B, 'TAKE_RED_CAP': 1, 'TAKE_TH_RED': -0.15, 'TAKE_RED_MIN': 50, 'TAKE_RED_MAXSP': 1})
    for tgr in (0.0, -0.10, -0.20):
        add(f'a3_tgred_{tgr:+.2f}_cap', {**B, 'TAKE_RED_CAP': 1, 'TAKE_TH_G_RED': tgr, 'TAKE_RED_MIN': 50})
    add('a3_tred_0.00_k40', {**B, 'TAKE_RED_CAP': 1, 'TAKE_TH_RED': 0.0, 'TAKE_RED_MIN': 70, 'TAKE_RED_KEEP': 40})

    # ---- Stage 1B: Latency-aligned (+5 ms) & enriched MBO linear forecasts fitted on [60, 1350) s (16)
    def m_v1(key):
        d = v1_fit[key]
        return {'COEF': tuple(d['coef']), 'INTERCEPT': d['intercept']}

    def m_v2(key):
        d = v2_fit[key]
        return {'V2_FEAT': 1, 'INS_PRIOR': 1.5, 'COEF': tuple(d['coef']), 'INTERCEPT': d['intercept']}

    add('b1_v1_lat5_H0.5_l20', {**B, **m_v1('lat5ms_H0.5_l20')})
    add('b1_v1_lat5_H0.5_l2200', {**B, **m_v1('lat5ms_H0.5_l2200')})
    add('b1_v1_lat5_H0.75_l2200', {**B, **m_v1('lat5ms_H0.75_l2200')})
    add('b1_v1_lat5_dual_075_025', {
        **B, **m_v1('lat5ms_H0.75_l2200'),
        'COEF_T': tuple(v1_fit['lat5ms_H0.25_l2200']['coef']),
        'INTERCEPT_T': v1_fit['lat5ms_H0.25_l2200']['intercept'],
    })
    add('b1_v1_lat5_dual_050_025', {
        **B, **m_v1('lat5ms_H0.5_l2200'),
        'COEF_T': tuple(v1_fit['lat5ms_H0.25_l2200']['coef']),
        'INTERCEPT_T': v1_fit['lat5ms_H0.25_l2200']['intercept'],
    })

    add('b2_v2_lat0_H0.5_l2200', {**B, **m_v2('lat0ms_H0.5_l2200')})
    add('b2_v2_lat5_H0.5_l20', {**B, **m_v2('lat5ms_H0.5_l20')})
    add('b2_v2_lat5_H0.5_l2200', {**B, **m_v2('lat5ms_H0.5_l2200')})
    add('b2_v2_lat5_H0.5_l2800', {**B, **m_v2('lat5ms_H0.5_l2800')})
    add('b2_v2_lat5_H0.75_l2200', {**B, **m_v2('lat5ms_H0.75_l2200')})
    add('b2_v2_lat5_H0.25_l2200', {**B, **m_v2('lat5ms_H0.25_l2200')})

    # Multi-horizon blend (0.25 * H0.25 + 0.50 * H0.5 + 0.25 * H0.75)
    c25 = np.array(v2_fit['lat5ms_H0.25_l2200']['coef'])
    c50 = np.array(v2_fit['lat5ms_H0.5_l2200']['coef'])
    c75 = np.array(v2_fit['lat5ms_H0.75_l2200']['coef'])
    c_blend = tuple(round(float(x), 6) for x in (0.25 * c25 + 0.50 * c50 + 0.25 * c75))
    i_blend = round(float(
        0.25 * v2_fit['lat5ms_H0.25_l2200']['intercept']
        + 0.50 * v2_fit['lat5ms_H0.5_l2200']['intercept']
        + 0.25 * v2_fit['lat5ms_H0.75_l2200']['intercept']
    ), 6)
    add('b2_v2_lat5_blend', {**B, 'V2_FEAT': 1, 'INS_PRIOR': 1.5, 'COEF': c_blend, 'INTERCEPT': i_blend})

    add('b2_v2_lat5_dual_075_025', {
        **B, **m_v2('lat5ms_H0.75_l2200'),
        'COEF_T': tuple(v2_fit['lat5ms_H0.25_l2200']['coef']),
        'INTERCEPT_T': v2_fit['lat5ms_H0.25_l2200']['intercept'],
    })
    add('b2_v2_lat5_dual_050_025', {
        **B, **m_v2('lat5ms_H0.5_l2200'),
        'COEF_T': tuple(v2_fit['lat5ms_H0.25_l2200']['coef']),
        'INTERCEPT_T': v2_fit['lat5ms_H0.25_l2200']['intercept'],
    })

    v1_names = ['ib1', 'ia1', 'ib2', 'ia2', 'icnt', 'qi', 'qi2', 'qis', 'f100', 'f1s', 'dm100', 'dm1s', 'dm10s', 'half', 'sp2']
    npz_v2 = Path('.tmp_rec/rec_v2_1350.npz')
    c_ins, i_ins = fit_subset_on_npz(npz_v2, v1_names + ['ib0', 'ia0', 'wb1', 'wa1', 'imp1', 'join1'])
    c_can, i_can = fit_subset_on_npz(npz_v2, v1_names + ['cxv50', 'cxt50', 'cxv200', 'dimb'])
    add('b2_v2_insonly_lat5_H0.5', {**B, 'V2_FEAT': 1, 'INS_PRIOR': 1.5, 'COEF': c_ins, 'INTERCEPT': i_ins})
    add('b2_v2_canonly_lat5_H0.5', {**B, 'V2_FEAT': 1, 'INS_PRIOR': 1.5, 'COEF': c_can, 'INTERCEPT': i_can})

    # ---- Stage 1C: Execution microstructure & queue preservation (16)
    for h in (0.08, 0.15, 0.25, 0.35):
        add(f'c1_hyst_{h:.2f}', {**B, 'QUOTE_HYST': h})
    add('c2_casc_0.35_p0.0', {**B, 'CASC_FRAC': 0.35, 'CASC_PMAX': 0.0})
    add('c2_casc_0.25_p0.0', {**B, 'CASC_FRAC': 0.25, 'CASC_PMAX': 0.0})
    add('c2_casc_0.35_p-0.2', {**B, 'CASC_FRAC': 0.35, 'CASC_PMAX': -0.2})
    add('c2_casc_0.50_p-0.2', {**B, 'CASC_FRAC': 0.50, 'CASC_PMAX': -0.2})
    add('c3_prior_1.0', {**B, 'INS_PRIOR': 1.0})
    add('c3_prior_2.0', {**B, 'INS_PRIOR': 2.0})
    add('c4_slip_1.00', {'TAKE_SLIP_TH': 1.0})
    add('c4_slip_1.25', {'TAKE_SLIP_TH': 1.25})
    add('c4_slip_1.75', {'TAKE_SLIP_TH': 1.75})
    add('c5_cool_0', {**B, 'TAKE_COOL_US': 0})
    add('c5_cool_20k', {**B, 'TAKE_COOL_US': 20_000})
    add('c6_kd_1', {**B, 'KEEP_DEEP': 1})

    out = ROOT / 'results' / 'stage1_configs.json'
    out.write_text(json.dumps(cfgs, indent=2))
    print(f'Wrote {len(cfgs)} configs to {out}')


if __name__ == '__main__':
    main()
