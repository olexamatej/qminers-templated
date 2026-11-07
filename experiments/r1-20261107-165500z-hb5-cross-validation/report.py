"""Generate post-evaluation evidence/report, without altering selection or fitting."""
import csv
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import numpy as np
from experiment_tools.time_splits import Fold


def main():
    batch = Path(sys.argv[1])
    cache = Path(sys.argv[2])
    rows = json.loads((batch/'folds.json').read_text())
    aggregate = json.loads((batch/'aggregate.json').read_text())
    selection = json.loads((batch/'selection.json').read_text())
    z = np.load(cache/'labels.npz')
    audit = []
    for r in rows:
        key = f'{r["method"]}-{r["fold"]}'
        p = batch/key
        fit = json.loads((p/'fit.json').read_text())
        f = fit['fold']
        fold = Fold(f['method'], f['fold'], tuple(tuple(x) for x in f['training']), tuple(f['validation']))
        mask = fold.training_mask(z['information_start'],z['information_end']) & z['label_available']
        assert hashlib.sha256(np.packbits(mask).tobytes()).hexdigest() == fit['mask_sha256']
        assert mask.sum() == fit['training_rows']
        lo, hi = fold.validation
        assert not np.any(mask & (z['information_end'] >= lo) & (z['information_start'] < hi))
        assert r['start_s']*1e6 <= r['last_market_us'] < r['end_s']*1e6
        request = json.loads((p/'request.json').read_text())
        assert request['engine'] == 'simulator._engine_native'
        assert request['strategy_sha256'] == 'f2747b98c75305e9d73efcecb9fdb62bce862259ee73be3e5bfa43cc7609bd58'
        assert request['config']['order_accept_delay_ms'] == 5
        assert request['config']['max_position'] == 100
        assert request['config']['max_potential_position'] == 1000
        assert request['config']['position_breach_penalty_per_second'] == 10000
        assert request['config']['public_depth'] == 20
        audit.append({'run':key,'training_rows':int(mask.sum()),'training_mask_verified':True,
                      'no_information_overlap':True,'correct_validation_endpoint':True,
                      'native_engine':True,'unchanged_policy_source':True,'competition_settings':True})
    (batch/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    d=np.load(cache/'market.npy',mmap_mode='r')
    regimes=[]
    for lo,hi in sorted(set((r['start_s'],r['end_s']) for r in rows)):
        start,end=np.searchsorted(d[:,0],np.array([lo,hi])*1e6)
        a=d[start:end]
        mid=(a[:,1]+a[:,2])/2
        idx=np.searchsorted(a[:,0],np.arange(int(lo*1e6),int(hi*1e6),1_000_000),side='right')-1
        sampled=mid[np.maximum(idx,0)]
        regimes.append({'start_s':lo,'end_s':hi,'events':int(len(a)),
                        'mid_change_ticks':float(mid[-1]-mid[0]),
                        'mid_range_ticks':float(mid.max()-mid.min()),
                        'realized_volatility_1s_ticks':float(np.std(np.diff(sampled),ddof=1)),
                        'mean_spread_ticks':float(np.mean(a[:,2]-a[:,1])),
                        'aggressive_volume':int(np.sum(a[:,9]+a[:,10]))})
    (batch/'regimes.json').write_text(json.dumps(regimes,indent=2)+'\n')
    assert rows[5]['pnl'] == rows[10]['pnl'], 'Identical first forward folds must reproduce'
    final=json.loads((batch/'final/holdout-1/outcome.json').read_text())['metrics']
    labels={'purged_kfold':'Purged K-Fold','expanding':'Expanding','rolling':'Rolling'}
    text=['# HB5 cross-validation comparison', '',
          'All 15 requested validation runs completed on the actual Round 1 CSV; one subsequent final replay completed. This is exposed-data robustness evidence, not a previously unseen holdout or a private competition result.', '',
          f'Attribution: olexamatej / gpt-6.1-sol / medium. Batch: `{batch.name}`. [Per-fold CSV](runs/'+batch.name+'/folds.csv), [JSON](runs/'+batch.name+'/folds.json), [aggregate CSV](runs/'+batch.name+'/aggregate.csv), [aggregate JSON](runs/'+batch.name+'/aggregate.json), [curves](runs/'+batch.name+'/curves.html), [mask/settings audit](runs/'+batch.name+'/audit.json).', '',
          '| Validation method | Mean PnL | Worst PnL | Max DD (1s) | Mean local score | Stability (CV) | Mean PnL/s |',
          '| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
    for method,a in aggregate.items():
        text.append(f'| {labels[method]} | {a["pnl"]["mean"]:.2f} | {a["pnl"]["min"]:.2f} | {a["max_drawdown_1s"]["max"]:.2f} | {a["local_objective_score"]["mean"]:.2f} | {100*a["stability_cv_pnl_per_second"]:.2f}% | {a["pnl_per_second"]["mean"]:.3f} |')
    text += ['', 'Mean local score is the engine’s penalty-adjusted PnL objective. **Official private competition score is unavailable**. Purged folds last 1920 s; forward folds last 1200 s. Use PnL/s to compare durations, while retaining the coverage difference: Purged K-Fold validates [0,9600), whereas both forward methods validate only [3600,9600). Their means therefore also reflect different market periods. Stability is sample standard deviation / absolute mean PnL/s (lower means less variation). Max DD is the largest sampled peak-to-trough loss among the five runs, with a zero initial equity point; one-second sampling can miss intra-second drawdowns.', '',
             '| Method | Fold | Validation [s) | Training rows | PnL | PnL/s | DD (1s) | Fills | Volume | Mean abs inv | Max abs inv | Penalty |',
             '| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for r in rows:
        text.append(f'| {labels[r["method"]]} | {r["fold"]} | {r["start_s"]:.0f}–{r["end_s"]:.0f} | {r["training_rows"]} | {r["pnl"]:.2f} | {r["pnl_per_second"]:.3f} | {r["max_drawdown_1s"]:.2f} | {r["fills"]} | {r["traded_volume"]} | {r["mean_abs_inventory"]:.2f} | {r["max_abs_inventory"]} | {r["breach_penalty"]:.2f} |')
    text += ['', 'Aggregate mean, median, sample standard deviation, minimum and maximum for PnL, PnL/s, drawdown, local score, inventory exposure, fills, fill rate and volume are preserved in the aggregate artifacts. Fills are distinct filled order IDs; fill rate divides that count by all submitted passive/take/unwind orders. Maximum inventory is observed on every private update, and mean absolute inventory integrates the exact durations between inventory changes through terminal drain. Curves are one-second samples. Maker revenue, realized spread and post-fill markouts were not collected and remain null.', '',
             '| Window [s) | Mid change (ticks) | Mid range (ticks) | 1s mid volatility | Mean spread | Events |',
             '| --- | ---: | ---: | ---: | ---: | ---: |']
    for r in regimes:
        text.append(f'| {r["start_s"]:.0f}–{r["end_s"]:.0f} | {r["mid_change_ticks"]:.1f} | {r["mid_range_ticks"]:.1f} | {r["realized_volatility_1s_ticks"]:.3f} | {r["mean_spread_ticks"]:.3f} | {r["events"]} |')
    text += ['', 'These regime summaries were computed only after validation, for description, without retuning. Time-window performance and these observed price/flow differences do not establish a causal regime effect.', '',
             '**Interpretation and final selection.** Both forward protocols estimate deployable chronological behavior more faithfully than Purged K-Fold, which trains on future periods. Neither is certified as most statistically reliable from five overlapping folds of one exposed tape. Expanding and rolling share the same validation windows; their differences therefore come from the forecast training sample, while trading constants and cold-start state are fixed. The predeclared mean-PnL/s rule selected **'+labels[selection['method']]+'**. A larger historical dataset or recent history is favored only to the extent of the measured paired difference here, not as a general conclusion. Training windows overlap and fold scores are correlated; the displayed standard deviations are descriptive, not confidence intervals.', '']
    delta = [rows[5+k]['pnl'] - rows[10+k]['pnl'] for k in range(5)]
    text += [f'Paired expanding minus rolling PnL differences by fold: {", ".join(f"{v:+.2f}" for v in delta)}. Mean difference {float(np.mean(delta)):+.2f} per 1200-second window ({float(np.mean(delta))/1200:+.3f}/s); expanding wins {sum(v>0 for v in delta)}, rolling wins {sum(v<0 for v in delta)}, ties {sum(v==0 for v in delta)}. The first fold has identical training data and reproduces exactly.']
    paired = [(rows[5+k]['pnl_per_second'] + rows[10+k]['pnl_per_second'])/2 for k in range(5)]
    for label, k in (('Strongest', int(np.argmax(paired))), ('Weakest', int(np.argmin(paired)))):
        r=rows[5+k]
        regime=next(v for v in regimes if v['start_s']==r['start_s'] and v['end_s']==r['end_s'])
        text += [f'{label} forward window: [{r["start_s"]:.0f},{r["end_s"]:.0f}) s, average across methods {paired[k]:.3f}/s, mid change {regime["mid_change_ticks"]:+.1f} ticks, one-second mid volatility {regime["realized_volatility_1s_ticks"]:.3f} ticks.']
    for m,a in aggregate.items():
        text += [f'{labels[m]}: PnL range {a["pnl"]["min"]:.2f}–{a["pnl"]["max"]:.2f}; sample SD {a["pnl"]["std"]:.2f}; normalized SD {a["pnl_per_second"]["std"]:.3f}/s.']
    positive=all(r['pnl']>0 for r in rows)
    text += ['', f'Observed risk: maximum absolute inventory across development runs was {max(r["max_abs_inventory"] for r in rows)} lots; penalty-free inventory is only ±100. Penalties are already deducted from the reported objective. Positive PnL does not imply strict compliance with the penalty-free band.']
    text += ['', f'The preregistered all-fold-positive criterion {"passed" if positive else "failed"}. Positive reset-window results support local interval robustness only. The policy and feature family were historically developed on this tape; train-only coefficient fitting does not undo that prior model-selection exposure.', '',
             f'**Final replay:** method {labels[selection["method"]]}, training {selection["training"]} µs, validation [9600,12000) s. PnL **{final["pnl"]:.2f}**, **{final["pnl_per_second"]:.3f}/s**, sampled DD {final["max_drawdown_1s"]:.2f}, penalty {final["breach_penalty"]:.2f}, fills {final["fills"]}, volume {final["traded_volume"]}, max absolute inventory {final["max_abs_inventory"]}. Selection was saved before opening this interval; no settings changed afterwards. See [frozen selection](runs/{batch.name}/selection.json) and [final fit/configuration](runs/{batch.name}/final/holdout-1/fit.json). Earlier team/HB5 full-tape exposure means this is a reserved final replay for this task, not independent holdout evidence.', '',
             '**Reproduction:** build native (`uv run --extra native python build_native.py`), verify native module, then run `OPENBLAS_NUM_THREADS=1 .venv/bin/python experiments/'+HERE.name+'/run.py --data <registered CSV>`. This regenerates features from [0,9600), writes a new append-only batch, and runs all 15 validations. Inspect its saved selection, then invoke the same command with `--holdout <batch>` exactly once. Original manifests and final-opening records are preserved; custom-window runs use the documented manual research format. Each attempt stores original result, metadata, source snapshot, fitted coefficients, command, Git/environment/data identities and outcome. The immutable commit identifies all remaining simulator and harness source. Cache arrays are local bulk artifacts and must be regenerated for reproduction. Plot HTML uses Plotly CDN; underlying curves remain in CSV.', '',
             '**Decision:** archive as a reproducible robustness study; no core policy changes, promotion, synthetic data, or competition submission.']
    (HERE/'COMPARISON.md').write_text('\n'.join(text)+'\n')

if __name__=='__main__':
    main()
