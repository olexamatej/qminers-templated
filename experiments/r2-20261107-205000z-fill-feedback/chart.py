"""Build a self-contained interactive view of both frozen experiment grids."""
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
root=HERE.parents[1]
cohorts=[]
for identifier,label,prefix in [('r2-20261107-205000z-fill-feedback','Fill feedback','fill-'),('r2-20261107-204000z-directional-efficiency','Directional inventory','dir-')]:
    data=json.loads((root/'experiments'/identifier/'screen.json').read_text())
    baseline=next(r for r in data['rows'] if r['name']==data['baseline'])
    rows=[r for r in data['rows'] if r['name'].startswith(prefix) or r['name'].startswith('sym-')]
    cohorts.append(dict(label=label,baseline={'metrics':baseline['metrics']},rows=[{'name':r['name'],'params':{'FB_INCREASING_ONLY':r['params'].get('FB_INCREASING_ONLY')},'metrics':{key:r['metrics'][key] for key in ('pnl','drawdown_sampled')},'paired_wins':r['paired_wins']} for r in rows]))
html='''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>
body{margin:0;font-family:var(--font-sans,system-ui);color:var(--foreground,#e7eaf0);font-size:14px}p{margin:8px 0 12px;line-height:1.45}select{font:inherit;color:var(--foreground,#e7eaf0);background:var(--secondary,#242933);border:1px solid var(--border,#3b4350);border-radius:var(--radius,6px);padding:6px 9px;max-width:100%}svg{display:block;width:100%;height:300px;overflow:visible}.axis{stroke:var(--border,#596271)}.text{fill:var(--muted-foreground,#b2bac6);font-size:11px;font-family:var(--font-sans,system-ui)}circle{cursor:pointer;stroke:var(--background,#12151c);stroke-width:.7;opacity:.75}circle:hover,circle:focus{opacity:1;stroke:var(--foreground,#fff);stroke-width:2}#detail{min-height:52px;font-size:13px;color:var(--muted-foreground,#aeb7c5)}.note{font-size:12px;color:var(--muted-foreground,#aeb7c5)}</style></head><body>
<p><strong>187 configurations · 935 remote folds</strong><br>No variant met its registered improvement rule.</p>
<select id="campaign" aria-label="Experiment grid"></select>
<svg id="chart" viewBox="0 0 680 300" role="img" aria-label="Experiment profit improvement versus drawdown"></svg>
<p id="detail" aria-live="polite"></p><p class="note">Each dot is a new variant. Click or focus a dot for its result. Dashed lines mark the required ≥5% profit improvement and ≤10% drawdown increase. Five reset train-only accounts per configuration; continuous full-tape PnL is a separate measure.</p>
<script>const cohorts=__DATA__;const sel=document.querySelector('#campaign'),svg=document.querySelector('#chart'),detail=document.querySelector('#detail');const ns='http://www.w3.org/2000/svg';
function node(tag,a={},text){let n=document.createElementNS(ns,tag);Object.entries(a).forEach(([k,v])=>n.setAttribute(k,v));if(text!==undefined)n.textContent=text;svg.append(n);return n;}
cohorts.forEach((c,i)=>{let o=document.createElement('option');o.value=i;o.textContent=c.label+' ('+c.rows.length+' variants)';sel.append(o)});
function draw(){svg.replaceChildren();let c=cohorts[+sel.value],b=c.baseline.metrics,rows=c.rows.map(r=>({...r,x:100*(r.metrics.drawdown_sampled/b.drawdown_sampled-1),y:100*(r.metrics.pnl/b.pnl-1)}));let xmin=Math.min(-15,...rows.map(r=>r.x))-5,xmax=Math.max(15,...rows.map(r=>r.x))+5,ymin=Math.min(-10,...rows.map(r=>r.y))-3,ymax=Math.max(8,...rows.map(r=>r.y))+2;
const X=x=>62+(x-xmin)/(xmax-xmin)*590,Y=y=>256-(y-ymin)/(ymax-ymin)*220;let left=X(Math.min(10,xmax)),top=Y(ymax),bottom=Y(5);node('rect',{x:62,y:top,width:Math.max(0,left-62),height:Math.max(0,bottom-top),fill:'var(--success,#3ba277)',opacity:'.10'});
for(let i=0;i<=4;i++){let x=xmin+(xmax-xmin)*i/4,y=ymin+(ymax-ymin)*i/4;node('line',{x1:X(x),x2:X(x),y1:36,y2:256,class:'axis',opacity:'.25'});node('text',{x:X(x),y:274,'text-anchor':'middle',class:'text'},Math.round(x)+'%');node('line',{x1:62,x2:652,y1:Y(y),y2:Y(y),class:'axis',opacity:'.25'});node('text',{x:54,y:Y(y)+4,'text-anchor':'end',class:'text'},Math.round(y)+'%')}
node('line',{x1:X(10),x2:X(10),y1:36,y2:256,stroke:'var(--success,#3ba277)','stroke-dasharray':'5 4'});node('line',{x1:62,x2:652,y1:Y(5),y2:Y(5),stroke:'var(--success,#3ba277)','stroke-dasharray':'5 4'});
node('text',{x:62,y:20,class:'text'},'PnL change versus this campaign’s baseline');node('text',{x:357,y:298,'text-anchor':'middle',class:'text'},'Change in maximum sampled fold drawdown →');
function inspect(r){detail.textContent=r.name+': '+Math.round(r.metrics.pnl).toLocaleString()+' PnL ('+(r.y>=0?'+':'')+r.y.toFixed(2)+'%), drawdown '+Math.round(r.metrics.drawdown_sampled).toLocaleString()+', '+r.paired_wins+'/5 paired wins.'}
rows.forEach(r=>{let alt=r.name.startsWith('sym-')||r.params.FB_INCREASING_ONLY;let n=node('circle',{cx:X(r.x),cy:Y(r.y),r:4.5,fill:alt?'var(--chart-2,#9c8cfa)':'var(--chart-1,#5aafe9)',tabindex:0,'aria-label':r.name});let title=document.createElementNS(ns,'title');title.textContent=r.name+' · '+r.metrics.pnl.toFixed(2)+' PnL';n.append(title);n.addEventListener('click',()=>inspect(r));n.addEventListener('focus',()=>inspect(r))});
node('circle',{cx:X(0),cy:Y(0),r:6,fill:'var(--foreground,#fff)'});detail.textContent='Baseline: '+Math.round(b.pnl).toLocaleString()+' PnL · '+Math.round(b.drawdown_sampled).toLocaleString()+' maximum sampled fold drawdown. Best new variant: '+Math.round(Math.max(...rows.map(r=>r.metrics.pnl))).toLocaleString()+' PnL.';}
sel.addEventListener('change',draw);draw();</script></body></html>'''.replace('__DATA__',json.dumps(cohorts,separators=(',',':')))
(HERE/'results.html').write_text(html)
print(HERE/'results.html')
