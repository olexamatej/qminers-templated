from pathlib import Path
import csv,json,hashlib
p=Path('sprint/betA');root=Path('sprint/runs');grid=json.loads((p/'grid.json').read_text())
def read(name):
    q=root/name;r=json.loads((q/'result.json').read_text())
    pts={int(float(z['elapsed_s'])):float(z['pnl']) for z in csv.DictReader((q/'pnl.csv').open())}
    return dict(pnl=r['pnl'],penalty=r['breach_penalty'],h1=pts[1800],h2=pts[3599]-pts[1800])
b=read('betA-off');ref=read('lane2-both-w0.5-f1')
assert b==ref,(b,ref)
assert (root/'betA-off/pnl.csv').read_bytes()==(root/'lane2-both-w0.5-f1/pnl.csv').read_bytes()
rows=[]
for item in grid['grid']:
    cfg=item['cfg']
    if not (root/f'betA-{cfg}'/'result.json').exists():continue
    r=read(f'betA-{cfg}')
    r.update(cfg=cfg,delta=r['pnl']-b['pnl'],delta_pct=100*(r['pnl']/b['pnl']-1),delta_h1=r['h1']-b['h1'],delta_h2=r['h2']-b['h2'],strategy=f'sprint/betA/{cfg}.py')
    r['accepted']=r['delta_h1']>0 and r['delta_h2']>0
    r['penalty_not_growing']=r['penalty']<=b['penalty']
    r['source_sha256']=hashlib.sha256(Path(r['strategy']).read_bytes()).hexdigest()
    rows.append(r)
accepted=[r for r in rows if r['accepted']]
best=max(accepted or rows,key=lambda r:r['pnl']) if rows else None
record=dict(attribution=grid['attribution'],baseline=b,off_exact_parity=True,rows=rows,complete=len(rows)==len(grid['grid']),best=best)
(p/'results.json').write_text(json.dumps(record,indent=2))
research=json.loads((p/'research.json').read_text())
lines=['# betA — reziduální R3 forecast k C003','', 'Dominik Huml · gpt-6.1-sol · high. Sprint bez registrace, commitů, pushů a submitu.','',
'Hypotéza: deep-insert přecenění a R3 momentum nesou další informaci nad nezměněným HB25 a filtered insert FV C003. Mechanismus: lineární reziduum přičtené do `pred`, clip ±6 před vahou; původní execution/risk parametry zachovány.','',
'Fit jen [0,1350) s, po 10s warmupu a 5s purgu; poslední label '+str(grid['last_fit_label_us'])+' µs. OOS [1350,3600) s, 50ms sampling; target mid(t+1s)−mid(t+5ms). Pozorování a koeficienty jsou v observations.npz / research.json / fits.json. Překrývající se labely nejsou nezávislé vzorky.','',
'Grid osmi konfigurací zafixován '+grid['frozen_at']+' před prvním candidate replayem. D=deep100+deep500; DM=D+mom1; DMR=DM+mom10; DV=DM+deep500×hot. Každá sada má váhu 0.5/1.0.','',
'## Signal research','', '| feature | OOS corr 1s | reziduální corr 1s | OOS corr 5s | reziduální corr 5s |','|---|---:|---:|---:|---:|']
for r in research['features']:lines.append(f"| {r['feature']} | {r['oos_corr']:.4f} | {r['residual_corr']:.4f} | {r['oos_corr_5s']:.4f} | {r['residual_corr_5s']:.4f} |")
lines+=['','Deep sign = −strana orderu; walls ≥1000 vyřazeny. Detekce je z veřejných snapshotů do 20 ticků; cancely jsou proxy ze zmizení/úbytku objednávek po odečtení fills, s filtrem visibility boundary. Ladder používá jen již pozorovaný druhý order za 2ms. Hot = min(2,sqrt(RV10s/10)/3), RV z kauzálních změn midu. Reziduum = budoucí změna − (HB25 pred + C003 FV).','',
'## Kontinuální train replay','', '| cfg | PnL | Δ | ΔH1 | ΔH2 | penalty |','|---|---:|---:|---:|---:|---:|',f"| C003/off | {b['pnl']:.2f} | 0 | 0 | 0 | {b['penalty']:.2f} |"]
for r in rows:lines.append(f"| {r['cfg']} | {r['pnl']:.2f} | {r['delta']:+.2f} | {r['delta_h1']:+.2f} | {r['delta_h2']:+.2f} | {r['penalty']:.2f} |")
if best:
    lines+=['',f"Průběžně nejlepší: `{best['strategy']}`; Δ {best['delta_pct']:+.2f} %, obě půlky {'ANO' if best['accepted'] else 'NE'}, penalty neroste {'ANO' if best['penalty_not_growing'] else 'NE'}. Dokončeno {len(rows)}/8 konfigurací."]
lines+=['','Ověření: off replay má přesnou shodu result i celého 1s pnl.csv s C003 (330084.76). check.py ověřuje deep směr a expiraci, walls, kauzální ladder, fill/cancel separaci, trade flow, momentum/expiraci a standalone import/API AST scan. Reálné replaye používají native backend. WF ponechán leadovi; tyto výsledky jsou train screening s OOS výběrem features, nikoliv nezávislý finální benchmark.']
(p/'REPORT.cs.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines[lines.index('## Kontinuální train replay'):]))
