"""Markdown result tables from wf_sweep / qminers-remote-sweep jsonl outputs.

usage: tables.py <baseline_total> <file.jsonl>[:label] [more.jsonl:label ...]
"""
import json
import sys

base = float(sys.argv[1])
for spec in sys.argv[2:]:
    parts = spec.split(':')
    path = parts[0]
    label = parts[1] if len(parts) > 1 else path
    rows = [json.loads(l) for l in open(path) if l.strip()]
    rows = [r for r in rows if r.get('total_pnl') is not None]
    rows.sort(key=lambda r: -r['total_pnl'])
    print(f"**{label}** ({len(rows)} configurations, baseline {base})\n")
    print('| name | total | Δ | folds | penalty | params |')
    print('| --- | ---: | ---: | --- | ---: | --- |')
    for r in rows:
        folds = ' '.join(f"{f['pnl']:.0f}" for f in r['folds'])
        params = ', '.join(f"{k}={v}" for k, v in sorted(r['params'].items())) or 'default'
        print(f"| {r['name']} | {r['total_pnl']:.2f} | {r['total_pnl'] - base:+.0f} | {folds} "
              f"| {r.get('total_penalty', r.get('total_penalty'))} | {params} |")
    print()
