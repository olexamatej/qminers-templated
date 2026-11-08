"""a8: full-window [0,3600) screens (baseline there: pnl 330084.76, penalty 889)."""
import json
import subprocess
import sys
import time

CFGS = [
    {"JS_SWEEP": 5, "JS_SWEEP_VOL": 300, "JS_DIR": 1, "JS_QTY": 600, "JS_EXTRA": 300, "OVR_HOLD_US": 40000, "OVR_HOLD_PRED": None, "JS_HOLD_US": 40000, "JS_TP": 8},
    {"JS_SWEEP": 5, "JS_SWEEP_VOL": 300, "JS_DIR": 1, "JS_QTY": 600, "JS_EXTRA": 300, "OVR_HOLD_US": 20000, "OVR_HOLD_PRED": None, "JS_HOLD_US": 20000, "JS_TP": 4},
    {"JS_SWEEP": 6, "JS_SWEEP_VOL": 300, "JS_DIR": 1, "JS_QTY": 600, "JS_EXTRA": 300, "OVR_HOLD_US": 40000, "OVR_HOLD_PRED": None, "JS_HOLD_US": 40000, "JS_TP": 8},
    {"JS_SWEEP": 7, "JS_SWEEP_VOL": 500, "JS_DIR": 1, "JS_QTY": 600, "JS_EXTRA": 300, "OVR_HOLD_US": 60000, "OVR_HOLD_PRED": None, "JS_HOLD_US": 60000, "JS_TP": 8},
    {"JS_SWEEP": 4, "JS_SWEEP_VOL": 200, "JS_DIR": 1, "JS_QTY": 200, "JS_EXTRA": 100, "OVR_HOLD_US": 20000, "OVR_HOLD_PRED": None, "JS_HOLD_US": 20000, "JS_TP": 4},
    {"JS_SWEEP": 4, "JS_SWEEP_VOL": 200, "JS_DIR": -1, "JS_QTY": 200, "JS_EXTRA": 100, "OVR_HOLD_US": 20000, "OVR_HOLD_PRED": None, "JS_HOLD_US": 20000, "JS_TP": 4},
]
out = 'experiments/r3-20261108-025000z-over-band/a8/local_full.jsonl'
for p in CFGS:
    t = time.time()
    r = subprocess.run(['uv', 'run', 'python', 'experiments/r3-20261108-025000z-over-band/local_run.py',
                        json.dumps(p), '0', '3600', '--base',
                        'experiments/r3-20261108-025000z-over-band/a8/base_a8.py'],
                       capture_output=True, text=True)
    line = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else json.dumps({'params': p, 'error': r.stderr[-300:]})
    try:
        d = json.loads(line)
        s = d.get('stats', {})
        print(f"{d['pnl']:>11.2f} pen={d.get('penalty'):>8} ev={s.get('event_iocs')} ep={s.get('over_episodes')} "
              f"unw={s.get('unwinds')} {time.time()-t:4.0f}s {json.dumps(p)}", flush=True)
    except Exception:
        print('ERR', line[:300], flush=True)
    with open(out, 'a') as f:
        f.write(line + '\n')
