"""Render compact tables and check persisted evidence, without replay."""
import json,csv
from pathlib import Path
P=Path(__file__).resolve().parent
r=json.loads((P/'results.json').read_text())
lines=['# R2 refit results (headline)','', 'F4 **PASS**, F5 **FAIL**; joint prediction **FAIL**. F5 high-vol markout exceeds low-vol at both horizons. No inference that markout equals trading PnL.','', 'Attribution: Dominik Huml / gpt-6.1-sol / low. Prediction commit: `aa3b86fda58109c7768a12c5a18dae4356ab681f`; refit implementation: `0d27627e`.','', '## Volatility terciles: passive fills','', '| Fold | trailing 10s sum abs delta mid | lots | eligible lots 1s / 5s | 1s ticks/lot | 5s ticks/lot |','|---|---|---:|---:|---:|---:|']
for f in r['folds']:
    raw=P/f"F{f['fold']}"
    actual=json.loads((raw/'result.json').read_text()); plain=json.loads((raw/'plain_result.json').read_text())
    assert actual==plain and actual['pnl']=={4:13766.,5:19036.}[f['fold']]
    assert sum(x['lots'] for x in f['calibration'])==actual['traded_volume']
    assert sum(x['fills'] for x in f['calibration'])==sum(1 for _ in csv.DictReader((raw/'fills.csv').open()))
    assert f['last_event_us']<f['window'][1] and f['engine_final_us']<3600000000
    for x in f['vol']:
        lines.append(f"| F{f['fold']} | {x['group']} | {x['lots']} | {x['lots_1s']} / {x['lots_5s']} | {x['mo_1s']:+.4f} | {x['mo_5s']:+.4f} |")
lines+=['', 'Fixed cutoffs: low <=13, middle (13,28], high >28 ticks. Volatility is measured at the last public callback at/before fill, using the same HB5 b1/a1 midpoint series as the parent diagnostic. First 10 seconds of each fold are excluded from the volatility table to avoid incomplete trailing windows. No new thresholds were fitted. F1–F3 parent report clamps horizons at fold end; here horizons without a future observed midpoint inside the fold are excluded, so this is deliberately not a numerically identical boundary convention.','', '## Send-time calibration','', 'Cells: total lots; lot-weighted 1s / 5s markout (ticks). Empty cells have no fills. Separate horizon denominators are retained in calibration.csv and results.json.','', '| s·pred at send | actual liquidity | fill inventory role | F4 lots; 1s / 5s | F5 lots; 1s / 5s |','|---|---|---|---:|---:|']
def cell(x):
    if not x['lots']: return '0; — / —'
    return f"{x['lots']}; {x['mo_1s']:+.4f} / {x['mo_5s']:+.4f}"
for a,b in zip(r['folds'][0]['calibration'],r['folds'][1]['calibration']):
    assert a['group']==b['group']
    bn,kind,role=a['group'].split(' / ')
    lines.append(f'| {bn} | {kind} | {role} | {cell(a)} | {cell(b)} |')
for key in ('vol','calibration'):
    rows=[x for f in r['folds'] for x in f[key]]
    with (P/(key+'.csv')).open('w') as out:
        w=csv.DictWriter(out,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
lines+=['', 's is fill side (+1 buy, -1 sell). Prediction, inventory, touch and time are captured immediately before parent send_order; order ID is recorded on return. Role uses inventory before the individual match: increase if s·inv>=0, reduce if s·inv<0 without crossing zero, flip if inv_before·inv_after<0. Flat-to-position is increase; flattening exactly to zero is reduce. Maker/taker is joined to actual simulator trades by order ID, timestamp, price and quantity; every fill joins, and no user trade remains unmatched. Passive volatility categories follow parent strategy kind<8.','', '## Replay and checks','', 'Native simulator imported from read-only lead checkout. Dataset SHA-256 `'+r['data_sha256']+'`; strategy SHA-256 `'+r['strategy_sha256']+'`. Fold fit contents and hashes, explicit config, windows, runtime and engine timestamps are in results.json. Folds and instrumented/plain replays executed sequentially. No scoring outside the two authorized windows or at/after 3600000000 µs. Prefix reconstruction is performed by simulator replay-window support.','']
for f in r['folds']:
    lines.append(f"- F{f['fold']}: PnL {f['pnl']:.2f}, exact plain result equality; elapsed instrumented+plain {f['runtime_s']:.2f}s; warmup excluded passive lots {f['warmup_excluded_passive_lots']}; last market timestamp {f['last_event_us']}, engine final timestamp {f['engine_final_us']}.")
lines+=['', 'Verification: exact PnL anchors and full result equality; native import and data hash assertions; every fill send-state and trade-role join; aggregate calibration lots/fills reconcile with raw fills and simulator traded_volume; final timestamp bounds. No strategy change or causal PnL claim follows from this fill-conditioned diagnostic. Overall prediction does not replicate across both folds.','', 'Reproduce replay: `PYTHONPATH="$PWD:$L" PYTHONDONTWRITEBYTECODE=1 "$L/.venv/bin/python" research/r2_vol_oos_20261107/measure.py` with L as the lead path in measure.py (requires fresh F4/F5 output directories). Render and verify existing evidence: `python3 research/r2_vol_oos_20261107/report.py`. Historical fixed evidence is under fixed_historical/ and attempt1/, not headline. Raw fills/sends are each below 5 MB; large trade logs are ignored in final tree.']
(P/'RESULTS.md').write_text('\n'.join(lines)+'\n')
print('PASS: persisted result equality, PnL anchors, fill/lot reconciliation and timestamp bounds')
