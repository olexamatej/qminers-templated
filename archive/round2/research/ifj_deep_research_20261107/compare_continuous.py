"""Read existing, pinned receipts and isolate time coverage from account reset.

This script does not read market rows or run an economic backtest.
Run with the project's Python from the repository root.
"""
import bisect
import csv
import io
import json
import subprocess
from pathlib import Path

REF = 'd50735606bfafaca11ec7d223a358909db067e67'
BASE = 'experiments/r2-20261107-221000z-ifj-stack/full-native-124e92be/'
WF = {'ifj':173027,'jk2':175644,'jk2-fk07':177456,'jk2-fk07-cf':179431}


def git_text(path):
    return subprocess.check_output(['git','show',REF+':'+path],text=True)


def main():
    summary = json.loads(git_text(BASE+'summary.json'))
    rows = []
    for item in summary:
        name = item['name']
        curve = list(csv.DictReader(io.StringIO(git_text(BASE+'runs/'+name+'/pnl.csv'))))
        ts = [float(x['elapsed_s']) for x in curve]
        ps = [float(x['pnl']) for x in curve]
        assert ts == sorted(ts) and abs(ps[-1]-item['metrics']['pnl']) < 1e-8
        def at(t):
            index = bisect.bisect_right(ts,t)-1
            assert 0 <= t-ts[index] <= 1
            return ps[index]
        rows.append({'name':name,'source_sha256':item['source_sha256'],'wf_reset_accounts':WF[name],
                     'continuous_0_1350_sampled':at(1350),'continuous_1350_3600_sampled':at(3600)-at(1350),
                     'continuous_3600_end_sampled':ps[-1]-at(3600),'full':ps[-1],
                     'blocks_10min':item['blocks_10min'],
                     'window_boundary_note':'elapsed_s asof samples at nominal1350/3600, within one-second sample resolution; no resetting or liquidation'})
    cf = next(x for x in rows if x['name']=='jk2-fk07-cf')
    base = next(x for x in rows if x['name']=='jk2-fk07')
    delta = [x-y for x,y in zip(cf['blocks_10min'],base['blocks_10min'])]
    assert abs(sum(delta)-(cf['full']-base['full'])) < 1e-8
    result = {'source_ref':REF,'attribution':'Dominik Huml / gpt-6.1-sol / xhigh, analysis of existing receipts; original replay attribution retained in source README',
              'rows':rows,'confidence_increment_by_10min':delta,'confidence_full_delta':cf['full']-base['full'],
              'new_economic_replays':0,'original_replay_report':BASE+'README.md'}
    (Path(__file__).resolve().parent/'continuous-vs-reset.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'continuous_scored_period':{r['name']:r['continuous_1350_3600_sampled'] for r in rows},
                      'confidence_full_delta':result['confidence_full_delta'],'confidence_80_90min_delta':delta[8]},indent=2))


if __name__=='__main__':
    main()
