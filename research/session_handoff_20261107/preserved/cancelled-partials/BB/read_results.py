from pathlib import Path
import json,sys
for f in sys.argv[1:]:
 for l in Path(f).read_text().splitlines():
  r=json.loads(l);s=r.get('stats',{});print(r['tag'],round(r.get('pnl',0),2),r.get('traded_volume'),r.get('breach_penalty'),{k:round(v,4) if isinstance(v,float) else v for k,v in s.items() if k.startswith('bb')},r.get('error',''))
