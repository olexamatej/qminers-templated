"""Render measured results; full continuous replay is the user-requested headline."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[3];C=R/'research/ifjm67xx_20261107'

def load(p):return json.loads(Path(p).read_text())
def sleeve(d,kind,regime=None):
 gs=[g for k,g in d['groups'].items() if k.startswith(kind+'/') and (regime is None or k.split('/')[1]==regime)]
 n=sum(g['matured_lots'] for g in gs)
 return {'lots':sum(g['lots'] for g in gs),'matured_lots':n,'markout_1s':sum(g['markout_sum'] for g in gs)/n if n else None}
def fmt(x):return '—' if x is None else f'{x:,.2f}'

selection=load(C/'selection.json')['selected'];baseline=load(C/'diagnostics/baseline-full.json');base_pnl=baseline['result']['pnl']
summary={};normal={};fullfit={};validation=[]
for name in ['baseline','IFJm6701','IFJm6702','IFJm6703']:
 d=load(C/'diagnostics'/f'{name}-full.json');normal[name]=d
 summary[name]={'full':d['result'],'full_sampled_drawdown':d['sampled_drawdown'],'full_pnl_per_lot':d['result']['pnl']/d['result']['traded_volume'],
                'maker':sleeve(d,'maker'),'take':sleeve(d,'take'),'delta_full':d['result']['pnl']-base_pnl,
                'regimes':{reg:{kind:sleeve(d,kind,reg) for kind in ['maker','take']} for reg in ['calm','gated']},
                'no_room_callback_fraction':d['no_inventory_room_callbacks']/d['take_signal_callbacks'] if d['take_signal_callbacks'] else None}
 central=load(C/f'central-{name[4:]}.json') if name!='baseline' else load(C/'central-baseline.json')
 summary[name]['central_run']=central['run'];summary[name]['wf']=central['outcome']['metrics']
 for fold in range(1,6):
  diag=load(C/'diagnostics'/f'{name}-fold{fold}.json');expected=central['outcome']['folds'][fold-1]['metrics']
  assert diag['result']['pnl']==expected['pnl'],(name,fold,'observer changes PnL')
  assert diag['result']['traded_volume']==expected['traded_volume']
  validation.append({'name':name,'fold':fold,'pnl_and_volume_equal':True})
 for kind in ['maker','take']:
  ds=[load(C/'diagnostics'/f'{name}-fold{i}.json') for i in range(1,6)]
  groups=[sleeve(d,kind) for d in ds];n=sum(g['matured_lots'] for g in groups)
  summary[name]['wf_'+kind]={'lots':sum(g['lots'] for g in groups),'markout_1s':sum((g['markout_1s'] or 0)*g['matured_lots'] for g in groups)/n if n else None}
for name in ['IFJ_baseline','IFJm6701','IFJm6702','IFJm6703']:
 d=load(C/'diagnostics'/f'{name}_fullfit-full.json');fullfit[name]=d
summary['fullfit']={n:{'result':d['result'],'sampled_drawdown':d['sampled_drawdown']} for n,d in fullfit.items()}
summary['validation']=validation
summary['protocol']={'headline':'full continuous Round2 [67,5999996014)us, native, one account','selection':'five expanding train folds, no selection using full replay','fullfit':'all-public-tape fit, replay overlaps fit; in-sample','remote':'56 completed HTTP research-runner uploads, default train WF only; full continuous replay local native','fit':'15-feature OLS first1350s vs full tape, label mid(t+505ms)-mid(t+5ms), complete labels only'}
(C/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
text='''# IFJm67xx — full Round2 comparison

Attribution: **olexamatej / gpt-6.1-sol / medium**, detected from repository session metadata. Original IFJ author is LufyCZ / claude-opus-5-5 / xhigh; derivative work does not replace original authorship.

User requested three independent IFJ iterations, remote research uploads, first-prefix and full-tape training, then clarified that the headline must be the **entire tape from beginning to end** and authorized push to main. Full results below are one continuous account on all2,193,064 Round2 events, not the sum of reset folds.

Frozen baseline: commit4667b124, SHA256425774f352041bdccbbad56e4ed122b02700483b8223ec4b03dc8d35bb097823. Risk: +/-100 penalty-free band, hard1000, penalty10000/s, send/cancel5ms, public depth20, terminal opposite-market sweep. Original baseline is unchanged.

## Entire dataset, original fixed IFJ forecast

| Strategy | Full net PnL | Delta IFJ | PnL/lot | Sampled DD | Penalty | Volume | Maker1s mark/lot | IOC1s mark/lot |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
'''
for n in ['baseline','IFJm6701','IFJm6702','IFJm6703']:
 s=summary[n];r=s['full'];text+=f"| {n} | {fmt(r['pnl'])} | {fmt(s['delta_full'])} | {s['full_pnl_per_lot']:.4f} | {fmt(s['full_sampled_drawdown'])} | {fmt(r['breach_penalty'])} | {r['traded_volume']} | {fmt(s['maker']['markout_1s'])} | {fmt(s['take']['markout_1s'])} |\n"
text+='''
## Mechanism → actual outcome

- **IFJm6701 inventory:** q_target=100*tanh(2*pred), fair shift=-0.0005*(inventory-q_target), no reserved capacity in selected version. Target affects passive prices only; IOC never chases the target. Stronger skews and reserve20/40/60 all hurt train WF. Full gain131 consists of150 lower penalty and19 lower pre-penalty trading/valuation result. This does not demonstrate better inventory alpha.
- **IFJm6702 toxicity:** selected side gate estimates capture+0.6*side*forecast plus signed short flow/OFI/cancel/velocity, strength0.5, minimum expected edge0.1 tick. Keep original volatility gate and IOC policy. The ten-input online normalized SGD alternative also included queue ahead fraction and quote age, used only mature fill+1s labels and rule fallback before50 labels. It reduced profitable volume and lost PnL; all attempts retained. Best rule: WF+80, full-399. No meaningful contribution demonstrated.
- **IFJm6703 momentum:** retain original forecast; add0.1*clip(fresh50ms insert center -100ms center,+/-2) ticks. Requires fresh inserts on both sides. Hard fast/500ms disagreement filters were harmful and are off in selected version. Full+4623.82 (+0.98%), with258.18 more penalty; full sampled DD unchanged. A small development improvement, below the preregistered promotion criterion.

No track is stacked on another. Main baseline remains IFJ; selected derivatives are experimental artifacts under experiments/, not promoted to active strategies.

## Training on the whole tape (explicitly in-sample)

After policy freeze, refit original15 forecast inputs using OLS on all available Round2 complete examples; target is mid(t+505ms)-mid(t+5ms), label endpoints strictly before the fit boundary. Same receipt includes first1350s fit (24,313 samples) and full fit (111,989 samples). Features are market-only, history starts at tape beginning, no extra embargo, no label crosses fit end. The full-fit replay includes fit data and cannot establish out-of-sample performance.

| Model with full-tape coefficients | Full continuous PnL | Full penalty | Sampled DD |
| --- | ---: | ---: | ---: |
'''
for n,d in fullfit.items():text+=f"| {n} full-fit | {fmt(d['result']['pnl'])} | {fmt(d['result']['breach_penalty'])} | {fmt(d['sampled_drawdown'])} |\n"
text+='''
Full-tape refitting worsens trading in this experiment. This particular OLS forecast target/fit does not justify replacing original coefficients. Higher aggregate forecast correlation is not equivalent to better executable PnL. No training or parameter changes after this confirmation.

## Forward benchmark (separate from the full tape)

| Strategy | Train WF PnL | Paired wins vs IFJ | Penalty | Worst fold | Sampled max fold DD |
| --- | ---: | ---: | ---: | ---: | ---: |
'''
for n in ['baseline','IFJm6701','IFJm6702','IFJm6703']:
 s=summary[n];m=s['wf'];wins='—' if n=='baseline' else str(selection[n[4:]]['paired_wins'])+'/5'
 text+=f"| {n} | {fmt(m['pnl'])} | {wins} | {fmt(m['breach_penalty'])} | {fmt(m['worst_fold_pnl'])} | {fmt(m['drawdown_sampled'])} |\n"
text+='''
Five expanding account-reset windows1350–1800/1800–2250/2250–2700/2700–3150/3150–3600s, initial fraction.375, market-only prefix book reconstruction. Original forecast fixed from first1350s, no per-fold refit claim. Momentum also tested execution-aligned first-prefix coefficients and a matched refit control (168071 WF). Selection budget:36 initial+12 focused follow-ups, then4 exact repeats+4 full-fit research uploads=56 remote jobs. All56 completed; baseline/disabled controls match173027, and selected-source repeats reproduce all fold metrics exactly.

Primary criterion was>=2% aggregate improvement,>=4/5 paired wins,5/5 positive, penalty<=baseline+250, DD<=1.15baseline. **No selected derivative passes.** Full outcomes remain development evidence; all public R2 was already exposed and there are no untouched data in this repository. No organizer competition submission was made.

## Evidence and diagnostics

- [Frozen manifests](manifest.json), [focused wave](manifest-wave2.json), [final repeats/full-fit](manifest-final.json), [all search outcomes](ranking.json), [source selection](selection.json).
- [Client-received HTTP receipts](remote/): raw response/job/run IDs and exact uploaded source hashes. Secret URL and poll path are excluded. API exposes default WF only; full continuous results are local native replays, not mislabeled remote results.
- [Native central comparison](comparison.json), [exact score plan](plan.json), [full/forward diagnostics](diagnostics/), [machine-readable summary](summary.json), [fit receipts](fits/).
- Each diagnostic records source/data identity, fills/volume, penalty, inventory occupancy, sampled drawdown, calm/gated+spread markouts and EOF exclusions. All20 diagnostic fold replays reproduce central PnL and volume, verifying the wrapper does not change trading.
- Markouts use first public callback>=fill+1s and last observed public regime/spread. EOF-unmatured lots are excluded. Markouts are not sleeve PnL or independent counterfactuals. No-room counts refer to callbacks, not unique missed opportunities.
- Synthetic disabled controls match ordered actions, private events and results; reserved capacity leaves IOC band intact; online labels cannot update before maturity or twice; standalone imports/size/class checks pass. Integration evaluator/catalog/legacy execution/toxicity tests are preserved under checks/.
- One local central attempt failed before folds because the isolated checkout lacked its ignored data snapshot link; failure is retained, link corrected, fresh immutable run succeeded. HTTP attempts had no failures.

## Reproduce

From repository root, build native backend with `uv run --extra native python build_native.py`. Restore registered data cache as documented in experiments/WORKFLOW.cs.md. Use `uv run python experiment.py run --config experiments/configs/IFJm6701-selected.json` (likewise6702/6703), without --split, to create a new default forward record. Frozen original candidate bundles capture pre-integration evaluator code; after code changes register a new candidate rather than modifying old records. Exact old inputs remain in runs/source snapshots.

Full continuous replay: `PYTHONPATH=. uv run python research/ifjm67xx_20261107/tools/diagnose.py experiments/r2-20261107-215000z-ifjm6703-momentum/final/IFJm6703.py /tmp/IFJm6703-full.json`. Same command accepts each final/full-fit source. Full-tape training: record market-only features using parent record.py, then tools/fit_forecast.py; fit receipts preserve labels, cutoffs, input archive hash and coefficients.
'''
(C/'README.md').write_text(text)
# Append immutable economic evidence once; generation only owns catalog state blocks.
for track,r in selection.items():
 p=R/'experiments'/r['hypothesis']/'README.md';name=f'IFJm{track}';s=summary[name];ff=fullfit[name]['result'];base=s['full'];m=s['wf']
 with p.open('a') as f:
  f.write(f'''\n## Completed full-tape confirmation ({datetime.now(timezone.utc).isoformat()})

**Entire Round2, start to finish, one continuous account:** {base['pnl']:.2f} net PnL vs IFJ {base_pnl:.2f}; delta {s['delta_full']:+.2f}. Full penalty {base['breach_penalty']:.2f}, volume {base['traded_volume']}, sampled DD {s['full_sampled_drawdown']:.2f}, PnL/lot {s['full_pnl_per_lot']:.4f}. Maker1s mark/lot {fmt(s['maker']['markout_1s'])}; take1s mark/lot {fmt(s['take']['markout_1s'])}. All metrics and calm/gated regimes: [campaign report](../../research/ifjm67xx_20261107/README.md), [summary](../../research/ifjm67xx_20261107/summary.json).

Full-tape trained15-feature coefficients, same frozen policy: **{ff['pnl']:.2f} full PnL**, penalty {ff['breach_penalty']:.2f}. This is in-sample, not OOS. [Full-fit source](final/IFJm{track}_fullfit.py).

Forward WF: {m['pnl']:.2f}; {r['paired_wins']}/5 paired wins; central run `{s['central_run']}`; exact remote repeat matches. Decision: **archive as experimental variant, keep IFJ baseline**; preregistered full improvement criterion fails. Selected source: [IFJm{track}.py](final/IFJm{track}.py). User authorized full-data confirmation and push to main. No organizer submission.
''')
runtime=load(C/'runtime.json')
for t in runtime['experiment_ids']:
 runtime['nodes'][t+'.measure']={'state':'done','run':summary['IFJm'+t]['central_run'],'evidence':'research/ifjm67xx_20261107/summary.json'}
 runtime['nodes'][t+'.evaluate']={'state':'done','evidence':'research/ifjm67xx_20261107/README.md'}
 runtime['nodes'][t+'.integrate']={'state':'integrated','evidence':f"experiments/{runtime['experiment_ids'][t]}/final/IFJm{t}.py"}
(C/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n')
print('completed report; all20 diagnostic fold checks pass')
