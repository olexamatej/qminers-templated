"""Predeclared train-fold pressure labels and matched neutral controls; descriptive only."""
from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
import pandas as pd
from pressure_state import PressureState
from dashboard.build_market import sha256
from tools.tape_toolbox import verified, staging, seal

HERE = Path(__file__).resolve().parent


def endpoint_indices(times, start, fold_end):
    activation, exit_time = int(times[start]) + 5_000, int(times[start]) + 105_000
    if exit_time >= fold_end or exit_time > times[-1]:
        return None, 'boundary'
    j = int(np.searchsorted(times, activation, side='left')) - 1
    k = int(np.searchsorted(times, exit_time, side='left')) - 1
    if activation - times[j] > 100_000 or exit_time - times[k] > 100_000:
        return None, 'stale'
    return (j, k), None


def check_endpoints():
    times = np.array([0, 5_000, 105_000, 110_000])
    assert endpoint_indices(times, 0, 120_000) == ((0, 1), None)
    assert endpoint_indices(times, 0, 105_000) == (None, 'boundary')
    assert endpoint_indices(np.array([0, 200_000]), 0, 300_000) == (None, 'stale')


def analyse(pack, out):
    check_endpoints()
    pack, manifest = verified(pack, 'tape-features')
    plan = json.loads((HERE / 'plan.json').read_text())
    columns = ['event_index', 'timestamp_us', 'mid', 'bid', 'ask', 'spread', 'valid_book',
               'segment_id', 'trade_lots', 'signed_trade_lots']
    frame = pd.read_csv(pack / 'features.csv.gz', usecols=columns)
    values = {c: frame[c].to_numpy() for c in columns}
    t = values['timestamp_us']
    rows = []
    for fold in plan['folds']:
        lo, hi = fold['validation']
        first, stop = np.searchsorted(t, [lo, hi], side='left')
        state = PressureState()
        used_control_buckets = set()
        for i in range(int(first), int(stop)):
            valid = bool(values['valid_book'][i])
            state.step(int(t[i]), valid, int(values['trade_lots'][i]), int(values['signed_trade_lots'][i]))
            starts = [('pressure', 1 if side == 0 else -1) for side, active, _ in state.changes if active]
            bucket = int(t[i]) // 100_000
            if (valid and state.origin is not None and t[i] - state.origin >= 100_000
                    and state.volume >= 20 and abs(state.signed / state.volume) <= .2
                    and bucket not in used_control_buckets):
                used_control_buckets.add(bucket)
                starts += [('neutral', 1), ('neutral', -1)]
            for kind, sign in starts:
                indices, reason = endpoint_indices(t, i, hi)
                j, k = indices if indices else (i, i)
                if not reason and (not values['valid_book'][j] or not values['valid_book'][k]
                                   or values['segment_id'][j] != values['segment_id'][i]
                                   or values['segment_id'][k] != values['segment_id'][i]):
                    reason = 'invalid_or_gap'
                move = sign * (values['mid'][k] - values['mid'][j]) if not reason else None
                crossing = ((values['bid'][k] - values['ask'][j]) if sign > 0 else
                            (values['bid'][j] - values['ask'][k])) if not reason else None
                rows.append(dict(fold=fold['fold'], kind=kind, sign=sign, event_index=int(values['event_index'][i]),
                                 start_us=int(t[i]), time_block=int(t[i]) // 60_000_000,
                                 spread_bucket=min(3, int(values['spread'][i])),
                                 volume_bucket=0 if state.volume < 100 else 1 if state.volume < 500 else 2,
                                 entry_event_index=int(values['event_index'][j]), exit_event_index=int(values['event_index'][k]),
                                 censor_reason=reason, drift_ticks=move, crossing_ticks=crossing))
    samples = pd.DataFrame(rows)
    cell = ['fold', 'sign', 'time_block', 'spread_bucket', 'volume_bucket']
    controls = samples[samples.kind.eq('neutral') & samples.censor_reason.isna()]
    control_means = controls.groupby(cell).agg(control_drift=('drift_ticks', 'mean'),
                                              control_crossing=('crossing_ticks', 'mean'), control_count=('drift_ticks', 'size')).reset_index()
    cases = samples[samples.kind.eq('pressure')].merge(control_means, how='left', on=cell, validate='many_to_one')
    cases['excess_drift_ticks'] = cases.drift_ticks - cases.control_drift
    cases['excess_crossing_ticks'] = cases.crossing_ticks - cases.control_crossing
    summary = samples.groupby(['fold', 'kind']).agg(
        samples=('event_index', 'size'), labelled=('drift_ticks', 'count'),
        mean_signed_drift_ticks=('drift_ticks', 'mean'), mean_crossing_ticks=('crossing_ticks', 'mean')).reset_index()
    matched = cases.groupby('fold').agg(cases=('event_index', 'size'), matched=('excess_drift_ticks', 'count'),
                                       mean_excess_drift_ticks=('excess_drift_ticks', 'mean'),
                                       mean_excess_crossing_ticks=('excess_crossing_ticks', 'mean')).reset_index()
    result = dict(pressure_entries=len(cases), valid_pressure_labels=int(cases.drift_ticks.count()),
                  matched_pressure_labels=int(cases.excess_drift_ticks.count()),
                  mean_pressure_drift_ticks=float(cases.drift_ticks.mean()),
                  mean_pressure_crossing_ticks=float(cases.crossing_ticks.mean()),
                  mean_matched_excess_drift_ticks=float(cases.excess_drift_ticks.mean()),
                  mean_matched_excess_crossing_ticks=float(cases.excess_crossing_ticks.mean()),
                  censor_reasons=cases.censor_reason.fillna('valid').value_counts().to_dict(),
                  folds=json.loads(matched.to_json(orient='records')))
    with staging(out) as stage:
        samples.to_csv(stage / 'samples.csv.gz', index=False)
        cases.to_csv(stage / 'matched_cases.csv.gz', index=False)
        summary.to_csv(stage / 'summary.csv', index=False)
        matched.to_csv(stage / 'matched_folds.csv', index=False)
        (stage / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
        seal(stage, dict(format_version=1, kind='pressure-latency-analysis', dataset_id=manifest['dataset_id'],
                         feature_manifest_sha256=sha256(pack/'manifest.json'), plan_sha256=sha256(HERE/'plan.json'),
                         analysis_sha256=sha256(Path(__file__)), detector_sha256=sha256(HERE/'pressure_state.py'),
                         attribution=dict(member='LufyCZ', model='gpt-6.1-sol', reasoning_effort='xhigh'),
                         source_commit=__import__('subprocess').check_output(['git','rev-parse','HEAD'], text=True).strip(),
                         retrospective_fields=['drift_ticks', 'crossing_ticks', 'excess_*'],
                         semantics='Train scored folds only; cold detector resets; entry/exit proxy books strictly before '
                                   'entry+5ms and entry+105ms. Censor boundaries, gaps, invalid/stale quotes. '
                                   'Neutral matching by fold/sign/60s block/spread(1,2,3+)/volume(20-99,100-499,500+). '
                                   'A one-lot crossing proxy without actual orders, queue, impact or inventory; not strategy PnL.'))
    return result


if __name__ == '__main__':
    print(json.dumps(analyse(Path(sys.argv[1]), Path(sys.argv[2])), indent=2, allow_nan=False))
