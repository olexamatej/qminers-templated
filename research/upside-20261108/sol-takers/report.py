import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
from research import ROOT,BASE,BASE_RUN,ATTRIBUTION

records=[json.loads(x) for x in (ROOT/'attempts.jsonl').read_text().splitlines()]
base=json.loads((BASE_RUN/'result.json').read_text())
best=max(records,key=lambda r:r['metrics']['pnl'])
accepted=[r for r in records if r['delta']>0 and (r['block_60s_t'] or 0)>=2
          and r['metrics']['breach_penalty']<=base['breach_penalty']+1000
          and r['sampled_1s_drawdown']<=3144]
chosen=max(accepted,key=lambda r:r['metrics']['pnl']) if accepted else None
source=Path(chosen['source']) if chosen else BASE
(ROOT/'best.py').write_bytes(source.read_bytes())
selection={'selected':chosen['name'] if chosen else 'frozen baseline',
           'best_source':str(ROOT/'best.py'),'best_source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
           'best_experimental_name':best['name'],'accepted_candidate_names':[r['name'] for r in accepted],
           'attribution':ATTRIBUTION,'completed_at':datetime.now(timezone.utc).isoformat(),
           'attempt_count':len(records),'all_attempts_preserved':True,
           'verification':'6 scratch behavioral checks and4 actual CLI harness checks; no HTTP/API calls',
           'parameter_neighborhood_stability':'No positive paired-t>=2 mechanism found; no threshold/size neighborhood expanded. Frozen baseline existing five-point local region is reused as prior evidence, not newly rerun.',
           'prior_baseline_neighborhood':{'source':'/tmp/qminers-clean-round4/results/synthesis-research-round4.json','five_points_min_pnl':1302359.44,'five_points_max_pnl':1309303.69,'minimum_ratio_to_selected':0.9946962266638079},
           'limitation':'Every Round4 public row is TRAIN; these measured comparisons do not establish independent generalization.'}
(ROOT/'selection.json').write_text(json.dumps(selection,indent=2))
lines=['# Wider-spread ordinary taker research','',
       f"Selected: **{selection['selected']}**. No submission, deployment, repository edits, or Git changes.",'',
       'Frozen baseline: PnL **1,309,303.69**, inventory penalty **13,699.31**, sampled1s maximum drawdown **3,144**. The two supplied baseline result/curve pairs are byte-identical (`control-reuse.json`).','',
       '| Variant | PnL | Delta | paired60s t | Penalty | sampled1s DD | Temporal fifth deltas |',
       '|---|---:|---:|---:|---:|---:|---|']
for r in records:
    m=r['metrics'];f=', '.join(f'{v:+.2f}' for v in r['temporal_fifths_delta'])
    lines.append(f"| {r['name']} | {m['pnl']:,.2f} | {r['delta']:+,.2f} | {r['block_60s_t']:.3f} | {m['breach_penalty']:,.2f} | {r['sampled_1s_drawdown']:,.0f} | {f} |")
lines+=['','Each paired statistic uses100 successive60s PnL-difference increments (last block includes terminal liquidation). Fifth boundaries are elapsed0/1200/2400/3600/4800/final; they are descriptive, not evaluation splits. Curves contain6001 points through elapsed5999.993427s, representing every2,398,520-event continuous replay. All sources stayed unchanged during replay.','',
        '## Interpretation','',
        'Hypothetical touch-entry markouts did not translate into a measured executable improvement under these cost/confidence rules. A possible explanation is that ordinary wide takes add or displace trades in a policy already carrying forecast-aligned inventory and quoting inside wider spreads; that attribution is not established by these aggregate receipts. The tested mechanisms are calm entry, volatile-regime entry, direct OPF, short persistent signals, inventory-only recycling, and OPF/FV consensus at spreads2/3.','',
        selection['parameter_neighborhood_stability'],'',
        '## Verification','',
        'The scratch checks exercise actual callbacks/order requests: spread/cost/agreement gates, cooldown/settle gates, unchanged spread1 behavior, pending-IOC duplication, band-based sizing, continuous confirmation/reset, and reduce-only non-reversal. AST checks preserve every existing method except the narrow callback insertion and optional IOC size argument; the rider is identical. Four project CLI tests verify full-file continuity/weights, logs parity, overwrite refusal and empty-tape rejection. Tests are scratch-only, outside CI.','',
        'Commands (from `/tmp/qminers-clean-round4`):','',
        '```bash',
        '.venv/bin/python /tmp/r4-upside-sol-takers-20261108/verify.py',
        '.venv/bin/python evaluate.py /tmp/r4-upside-sol-takers-20261108/best.py data/round4_public.csv --output /tmp/r4-upside-sol-takers-20261108/reproduce-best-NEW',
        '```','',
        'The reproduction output must be a new directory. Exact commands for all six attempts are in their JSON receipts; raw evaluator stdout and complete curve/result paths are retained. `attempts.jsonl` includes hypothesis before run, all parameters, source/data hashes, attribution, runtime, metrics, block differences, fifths and artifacts.','',
        f"Attribution: {ATTRIBUTION['member']}; model `{ATTRIBUTION['model']}`; reasoning effort `{ATTRIBUTION['reasoning_effort']}`. All replays use5ms latency, free±100, hard1000, penalty10,000/s, unchanged Python simulator; maximum one replay concurrently in this lane.",'',
        selection['limitation'],'',
        '## Predeclared hypotheses and receipts','']
for r in records:
    lines += [f"- **{r['name']}**: {r['hypothesis']} Source SHA256 `{r['source_sha256']}`. Receipt `{r['name']}.json`; source `{r['name']}.py`; curve `{r['curve']}`."]
(ROOT/'REPORT.md').write_text('\n'.join(lines)+'\n')
print(json.dumps(selection,indent=2))
