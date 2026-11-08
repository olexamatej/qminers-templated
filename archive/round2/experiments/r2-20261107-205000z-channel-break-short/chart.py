"""Write a small interactive distribution chart from the completed evidence."""
import html
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
s=json.loads((HERE/'summary.json').read_text())
labels=[('short','Short targets'),('symmetric','Both directions'),('long','Long targets'),('contrarian','Fade declines'),('protection','Avoid long adds')]
rowgroups={
 'short':[r for r in s['rows'] if r['name'].startswith('s-')],
 'symmetric':[r for r in s['rows'] if r['name'].startswith('both-')],
 'long':[r for r in s['rows'] if r['name'].startswith('long-')],
 'contrarian':[r for r in s['rows'] if r['name'].startswith('fade-')],
 'protection':[r for r in s['rows'] if r['name'].startswith('protect-')],
}
vals=[r['pnl'] for group in rowgroups.values() for r in group if r['status']=='completed']
low=min(-10000,min(vals)//10000*10000)
high=max(110000,(max(vals)//10000+1)*10000)
width,height,left,right=700,285,125,665
scale=lambda x:left+(x-low)/(high-low)*(right-left)
svg=[f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="All measured channel strategies versus the volatility baseline" style="width:100%;height:auto;max-height:320px;font-size:13px;overflow:visible">']
for value in range(int(low),int(high)+1,20000):
 x=scale(value)
 svg.append(f'<line x1="{x}" x2="{x}" y1="26" y2="244" stroke="var(--border)"/><text x="{x}" y="267" text-anchor="middle" fill="var(--muted-foreground)">{value/1000:g}k</text>')
bx=scale(s['baseline']['pnl'])
svg.append(f'<line x1="{bx}" x2="{bx}" y1="20" y2="244" stroke="var(--foreground)" stroke-dasharray="5 4"/><text x="{bx}" y="13" text-anchor="middle" fill="var(--foreground)">Baseline 97.1k</text>')
for index,(key,label) in enumerate(labels):
 y=45+index*43
 group=rowgroups[key]
 svg.append(f'<text x="0" y="{y+4}" fill="var(--foreground)">{label}</text>')
 for n,row in enumerate(group):
  if row['status']!='completed':continue
  cy=y+((n%5)-2)*2.7
  x=scale(row['pnl'])
  title=html.escape(f"{row['name']}: {row['pnl']:,.0f} PnL, {row['delta']:+,.0f} vs baseline; {row['paired_wins']}/5 paired wins")
  svg.append(f'<circle tabindex="0" cx="{x:.2f}" cy="{cy:.2f}" r="3.7" fill="var(--chart-{index+1})" opacity=".62"><title>{title}</title></circle>')
 best=s['groups'][key]['best']
 svg.append(f'<circle cx="{scale(best["pnl"]):.2f}" cy="{y}" r="5" fill="var(--chart-{index+1})" stroke="var(--foreground)" stroke-width="1.3"><title>Best in family: {best["pnl"]:,.0f}</title></circle>')
svg.append('</svg>')
page='''<!doctype html><html><head><meta charset="utf-8"><style>body{margin:0;font-family:var(--font-sans);color:var(--foreground)}p{margin:0 0 14px}.note{color:var(--muted-foreground);font-size:12px;line-height:1.5}circle:hover,circle:focus{opacity:1;stroke:var(--foreground);stroke-width:2}</style></head><body>'''
page+=f'<p><strong>{s["completed"]} remote configurations · {s["scored_folds"]} scored folds</strong></p>'
page+=''.join(svg)
page+='<p class="note">Each dot is a configuration; outlined dots mark family leaders. Same five train windows, separate reset accounts. Hover for results. The arena’s reported ~250k uses a different evaluation.</p></body></html>'
(HERE/'results.html').write_text(page)
