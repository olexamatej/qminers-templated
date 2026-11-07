import csv,json,statistics
from pathlib import Path
p=Path(__file__).resolve().parent
rows=[json.loads(f.read_text()) for f in (p/'results').glob('*.json')]
assert len(rows)==60
by={(r['label'],r['fold']):r for r in rows}
labels=['base','A']+['seed'+str(i) for i in range(1,11)]
sums={l:sum(by[l,k]['pnl'] for k in range(1,6)) for l in labels}
vols={l:sum(by[l,k]['passive_s2_lots'] for k in range(1,6)) for l in labels}
assert all(by['base',k]['neutral'] for k in range(1,6))
assert round(sums['base'],2)==31497.52
assert round(sums['A'],2)==54420.87 and vols['A']==27810
assert vols['base']==89858
D=[sums[l]-sums['base'] for l in labels[2:]]
median=statistics.median(D); maximum=max(D); a=22923
verdict='PASS' if a>=maximum and a-median>=5000 else 'FAIL' if a<=median else 'INCONCLUSIVE'
with (p/'table.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['label','F1','F2','F3','F4','F5','sum','delta_vs_TSL0','passive_s2_lots','volume_F1','volume_F2','volume_F3','volume_F4','volume_F5'])
 for l in labels:w.writerow([l]+[by[l,k]['pnl'] for k in range(1,6)]+[round(sums[l],2),round(sums[l]-sums['base'],2),vols[l]]+[by[l,k]['passive_s2_lots'] for k in range(1,6)])
table='| Seed | F1 | F2 | F3 | F4 | F5 | Δ vs TSL0 | S≥2 pasivní loty |\n|---|---:|---:|---:|---:|---:|---:|---:|\n'
for l in labels:
 table+='| '+l+' | '+' | '.join(f'{by[l,k]["pnl"]:.2f}' for k in range(1,6))+f' | {sums[l]-sums["base"]:+.2f} | {vols[l]} |\n'
report=f'''# EDGE2 matched-volume placebo

Dominik Huml / gpt-6.1-sol / low. R2 train, five expanding refit window replays. p*=0.70 frozen in preregistration commit c41973b9 before measurement, based on prior seed-0 volume 28951. No tuning on measured seeds. Hypothesis and mechanism: EDGE2 selection adds value beyond reduced participation; placebo withdraws both passive quotes in seeded 1s blocks at spread≥2.

**Verdict: {verdict}.** Fixed ΔA +22923; placebo median {median:+.2f}, max {maximum:+.2f}; ΔA−median {a-median:+.2f}. A replay sum {sums['A']:.2f}, TSL0 {sums['base']:.2f} (actual unrounded Δ {sums['A']-sums['base']:.2f}).

{table}

Fold cells are absolute PnL; delta is five-fold sum minus TSL0. Full per-fold volumes are in table.csv and results/*.json. All ten seeds retained. Realized volume range {min(vols[l] for l in labels[2:])}–{max(vols[l] for l in labels[2:])}; target [26419.5,29200.5]. No post-measurement volume matching or seed rejection. All measured seeds meet the volume tolerance. Crucial limitation: the prescribed seed offset is tiny relative to 2**32. Across seconds 1350–3599, seeds 1–10 give only three distinct masks; seeds 1–4 equal seed 0, seeds 5–7 differ only at second 2645, seeds 8–10 only at seconds 2584 and 2645. All ten yield identical PnL and volumes. These are not ten independent randomizations; the formal FAIL replicates essentially the original seed-0 result and does not establish a robust placebo distribution. See hash_diagnostic.json. No hash change or additional seed search was performed.

Verification: all five TSL0 folds equal requested WF cents; instrumented and plain complete result dictionaries agree in all five. Additional verification.json proves zero-pull placebo source equals TSL0 in all five folds and seed1 plain/instrumented full results agree in all five folds. TSL0 passive S≥2 lots 89858 and A 27810 reproduce Opus D. Native backend asserted on each replay; local accelerator built before runs. Data SHA verified, prefix book reconstruction with start_us/end_us and account reset per process; fit coef/intercept injected per fold. End timestamps asserted inside R2 train. Four concurrent workers; uptime observed near 9–11, global process count unavailable in sandbox PID namespace, so ≤12 across campaigns cannot be independently certified.

This is train-only mechanism evidence, not independent holdout or submission authorization. All reference files in L were read-only. Source identities, settings and full simulator results are retained in provenance.json/results. reproduce with run.py and summarize.py; no persistent verification target created. Checks: experiment.py catalog --check returned stale=[]; git diff --check passed. No promotion or merge to main performed by this implementation worker.
'''
(p/'README.md').write_text(report)
(p/'summary.json').write_text(json.dumps(dict(verdict=verdict,delta_A=a,median_delta=median,max_delta=maximum,delta_A_minus_median=a-median,sums=sums,passive_s2_lots=vols),indent=2)+'\n')
print(report)
