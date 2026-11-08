"""Summarize full continuous PnL and sampled curves without selecting or tuning."""
from pathlib import Path
from datetime import datetime,timezone
import csv,json,hashlib,sys
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
rows=json.loads((HERE/'results.json').read_text());base=next(r for r in rows if r['name']=='ifj')['metrics']['pnl']
for row in rows:
 p=HERE/'runs'/row['name'];points=[(float(r['elapsed_s']),float(r['pnl'])) for r in csv.DictReader((p/'pnl.csv').open())]
 assert points[-1][0]>5999,'full tape must include all100 minutes'
 peak=dd=0
 for t,v in points:peak=max(peak,v);dd=max(dd,peak-v)
 row['sampled_drawdown']=dd;row['curve_end_s']=points[-1][0];row['delta_ifj']=row['metrics']['pnl']-base
 row['pnl_per_lot']=row['metrics']['pnl']/row['metrics']['traded_volume']
 blocks=[];prev=0
 for boundary in range(600,6001,600):
  vals=[v for t,v in points if t<=boundary];v=vals[-1] if vals else 0
  if boundary==6000:v=row['metrics']['pnl']
  blocks.append(v-prev);prev=v
 row['blocks_10min']=blocks
order=['ifj','jk2','jk2-fk07','jk2-fk07-cf'];rows.sort(key=lambda x:order.index(x['name']))
(HERE/'summary.json').write_text(json.dumps(rows,indent=2)+'\n')
paths=['simulator/main.py','simulator/simulator.py','simulator/models.py','simulator/strategy.py','simulator/_engine_native.pxd','simulator/_engine_native_helpers.pxi','build_native.py','pyproject.toml','uv.lock']
(HERE/'execution-source.json').write_text(json.dumps({'python':sys.version,'hashes':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths},'native_backend_assert':'simulator._engine_native verified immediately before launching unchanged CLI','recorded_utc':datetime.now(timezone.utc).isoformat()},indent=2)+'\n')
p=HERE/'README.md';txt=p.read_text().replace('Results: not run. Sources/hashes in manifest.json.','Results completed below. Sources/hashes in manifest.json.')
txt+='\n## Entire tape results\n\n| Source | Full PnL | Delta IFJ | Penalty | Sampled DD | Volume | PnL/lot |\n| --- | ---: | ---: | ---: | ---: | ---: | ---: |\n'
for r in rows:
 m=r['metrics'];txt+=f"| {r['name']} | {m['pnl']:.2f} | {r['delta_ifj']:+.2f} | {m['breach_penalty']:.2f} | {r['sampled_drawdown']:.2f} | {m['traded_volume']} | {r['pnl_per_lot']:.4f} |\n"
txt+='\nEach run retained the original CLI result.json/metadata.json/pnl.csv, command and source/data identity, stdout/stderr and runtime. Ten-minute block increments and exact curve duration are in summary.json. All sources are byte-identical to commit124e92be; no fitting or policy selection was performed. These are full continuous accounts, not the earlier WF totals173027–179431. Source/model authorship stays unchanged; this confirmation was run by olexamatej / gpt-6.1-sol / medium.\n'
p.write_text(txt)
parent=HERE.parent/'README.md'
with parent.open('a') as f:
 f.write('\n## User-requested full-tape confirmation of commit124e92be\n\nLocal native replay after user switched from unavailable remote full-tape mode: [full report and receipts](full-native-124e92be/README.md). One continuous account over the entire exposed Round2, unchanged frozen coefficients; no refit/tuning. Attribution: olexamatej / gpt-6.1-sol / medium.\n\n')
 f.write('| Source | Full net PnL | Delta IFJ | Penalty |\n| --- | ---: | ---: | ---: |\n')
 for r in rows:f.write(f"| {r['name']} | {r['metrics']['pnl']:.2f} | {r['delta_ifj']:+.2f} | {r['metrics']['breach_penalty']:.2f} |\n")
for r in rows:print(r['name'],r['metrics']['pnl'],r['delta_ifj'],r['sampled_drawdown'])
