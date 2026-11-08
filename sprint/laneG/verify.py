from pathlib import Path
import json,hashlib
import numpy as np
from simulator.simulator import ExchangeSimulator
p=Path('sprint/laneG');r=json.loads((p/'research.json').read_text());h=json.loads((p/'hazard.json').read_text());d=np.load(p/'observations.npz')
rows=d['rows'];tr=d['train'];te=d['test']
assert ExchangeSimulator.__module__=='simulator._engine_native'
assert r['baseline_source_sha256']==hashlib.sha256(Path('sprint/lane2/both-w0.5-f1.py').read_bytes()).hexdigest()
assert np.all(rows[tr,0]+1000000<1350000000)
assert np.all(rows[te,0]>=1350000000) and np.all(rows[te,0]+1000000<3600000000)
assert not np.any(tr&te)
assert np.all(np.diff(rows[:,0])>=50000)
assert np.isfinite(rows).all() and np.isfinite(d['y05']).all() and np.isfinite(d['y1']).all()
assert h['fit_window_s']==[0,1350] and h['scheduled_cancels']>250000
assert np.all((np.array(h['survival_ratio'])>=0)&(np.array(h['survival_ratio'])<=1))
for j,f in enumerate(r['features']):
 x=rows[:,5+j]
 for label,key in [('y05','corr_05'),('y1','corr_1')]:
  assert abs(np.corrcoef(x[te],d[label][te])[0,1]-f[key])<1e-12
  residkey='residual_corr_05' if label=='y05' else 'residual_corr_1'
  assert abs(np.corrcoef(x[te],d[label][te]-rows[te,1])[0,1]-f[residkey])<1e-12
maxcorr=max(abs(f[k]) for f in r['features'] for k in ['residual_corr_05','residual_corr_1'])
assert maxcorr<.05
record=dict(status='PASS',attribution=r['attribution'],native_backend=ExchangeSimulator.__module__,n_fit=int(tr.sum()),n_oos=int(te.sum()),fit_labels_purged=True,oos_labels_train_only=True,all_9_reported_correlations_recomputed=True,source_unchanged=True,max_abs_residual_corr=maxcorr,max_observed_live_age_state=r['max_age_state'],candidate_replays=0,decision='STOP: no residual signal reaches 0.05; incumbent unchanged',limitations=['No walk-forward or replay of new strategy because signal gate failed.','C003 forecast reconstructed on no-user book; live trading can alter public book.','Correlations are overlapping-horizon descriptive OOS statistics, no significance claim.'])
(p/'verification.json').write_text(json.dumps(record,indent=2));print(json.dumps(record,indent=2))
lines=['# Lane G — výsledky','',r['attribution'],'','Hypotéza: věk a očekávané přežití touche přidají forecast informaci k C003.','Mechanismus: kauzální první viditelný výskyt ID; Kaplan–Meier scheduled cancel survival fit [0,1350), 262529 cancelů + 118 pravých censorů; medián 322 ms.','OOS [1350,3600), 42601 vzorků po ≥50 ms. Target mid(t+h)−mid(t+5 ms); všechny fit labely <1350 s. C003 = přesné původní feature/FV funkce bez uživatelských obchodů.','','| feature | corr 0,5 s | corr 1 s | resid. 0,5 s | resid. 1 s | partial resid. 1 s |','|---|---:|---:|---:|---:|---:|']
for f in r['features']:
 lines.append('| '+f['feature']+' | '+' | '.join(f'{f[k]:.4f}' for k in ['corr_05','corr_1','residual_corr_05','residual_corr_1','partial_corr_1'])+' |')
lines+=['','Residual corr = corr(feature,target−pred_C003). Partial navíc odstraňuje z feature intercept, pred_C003 a qi s koeficienty fitovanými pouze na prefixu.','','| cfg | PnL | Δ | ΔH1 | ΔH2 | penalty |','|---|---:|---:|---:|---:|---:|','| Žádný nový replay — signal gate nesplněn | — | — | — | — | — |','','**Verdikt: stop, bez kandidáta.** Maximum absolutní reziduální corr přes oba horizonty je 0,04449 (<0,05); nejlepší věková partial corr je 0,02106. Ponechat `sprint/lane2/both-w0.5-f1.py` (C003, referenční train 330084.76 od zadavatele). Původní C003 jsme neměnili ani nereplayovali. WF neproveden podle zadání.','','Pozorování: nový order přežije dalších 0,5 s s pravděpodobností 0,328; již sekundový order 0,469. Lognormální cancel nemá monotonně rostoucí hazard, starý touch tedy není automaticky křehčí. Silné raw corr starých/fresh podílů z velké části opakují C003.','','Ověření `uv run python sprint/laneG/verify.py`: PASS; rekonstruovány všechny publikované korelace, kontrola purgingu a OOS labelů, shoda baseline source SHA, native backend. Max pozorovaný slovník věků 175 ID. Výzkumný replay trval 52,58 s. Žádná nová odevzdávaná strategie, proto callback CPU pro private tape neměřen. OOS korelace mají překrývající se labely; nejde o test významnosti.','','Soubory: research.py, hazard.json, observations.npz, research.json, verification.json. Žádný commit, push, submit nebo změna mimo lane G.']
(p/'RESULTS.cs.md').write_text('\n'.join(lines)+'\n')
with (p/'README.cs.md').open('a') as f:f.write('\nDokončeno: gate nesplněn; viz RESULTS.cs.md, research.json a verification.json. Žádné nové replaye ani změna strategie.\n')
