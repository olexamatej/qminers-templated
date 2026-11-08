from pathlib import Path
import csv, hashlib, json, subprocess
D=Path('sprint/betC')
base=330084.76
rows=[]
names=['baseline','disabled','oracle1s','blend1s','volatile1s','oracle1s-small','oracle1s-large','oracle0p5s','oracle5s']
for name in names:
    run=Path('sprint/runs/betC-'+name)
    if not (run/'result.json').exists(): continue
    r=json.loads((run/'result.json').read_text())
    source=D/('baseline_instrumented.py' if name=='baseline' else name+'.py')
    curve=list(csv.DictReader((run/'pnl.csv').open()))
    h1=float([x for x in curve if float(x['elapsed_s'])<1800][-1]['pnl'])
    row={'variant':name,**r,'delta':r['pnl']-base,'delta_pct':100*(r['pnl']/base-1),'H1':h1,'H2':r['pnl']-h1,'strategy_sha256':hashlib.sha256(source.read_bytes()).hexdigest()}
    rows.append(row)
    receipt={'attribution':'Dominik Huml · gpt-6.1-sol · high','purpose':'ORACLE_DIAGNOSTIC, never submit','command':['uv','run','--no-sync','exchange-simulator','--strategy',str(source),'--backtest','data/round3_train.csv','--log-dir',str(run),'--no-logs'],'strategy_sha256':row['strategy_sha256'],'data_sha256':json.loads((D/'plan.json').read_text())['train_sha256'],'head':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'outcome':'completed; result.json and pnl.csv inspected'}
    (run/'receipt.json').write_text(json.dumps(receipt,indent=2))
(D/'results.json').write_text(json.dumps(rows,indent=2))
print('variant | PnL | delta | delta % | penalty | fills | H1 | H2')
for r in rows:
 print(f"{r['variant']} | {r['pnl']:.2f} | {r['delta']:+.2f} | {r['delta_pct']:+.2f}% | {r['breach_penalty']:.2f} | {r['fills']} | {r['H1']:.2f} | {r['H2']:.2f}")
