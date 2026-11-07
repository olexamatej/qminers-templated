"""Upload frozen sources to the research runner; retain client receipts without secret poll URLs."""
import argparse,hashlib,json,time,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor,as_completed
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import urlsplit
R=Path(__file__).resolve().parents[3];C=R/'research/ifjm67xx_20261107'

def main():
    p=argparse.ArgumentParser();p.add_argument('--manifest',default=str(C/'manifest.json'));p.add_argument('--only',nargs='*');p.add_argument('--workers',type=int,default=6);a=p.parse_args()
    manifest=json.loads(Path(a.manifest).read_text());attr=manifest['attribution']
    env=Path('/home/metju/qminers-templated/.env')
    url=next(l.split('=',1)[1].strip().strip('\"\'') for l in env.read_text().splitlines() if l.startswith('RUNNER_URL=')).rstrip('/')
    private_path=urlsplit(url).path
    def clean(obj):
        text=json.dumps(obj).replace(url,'[REDACTED_RUNNER_URL]')
        if private_path and len(private_path)>8:text=text.replace(private_path,'/[REDACTED]')
        return json.loads(text)
    def req(route,data=None,headers=None):
        request=urllib.request.Request(url+route,data=data,headers=headers or {})
        with urllib.request.urlopen(request,timeout=45) as response:return json.load(response)
    records=C/'remote';records.mkdir(exist_ok=True)
    def work(row):
        path=records/f"{row['name']}.json"
        if path.exists():
            old=json.loads(path.read_text())
            if (old.get('response',{}).get('outcome') or {}).get('status') in ('completed','failed'):return row['name'],'saved'
            job=old.get('job')
            if not job:return row['name'],'ambiguous-prior-submit'
        else:
            src=(R/row['source']).read_bytes();assert hashlib.sha256(src).hexdigest()==row['sha256']
            old={'schema':'client-received-remote-v1','candidate':row,'attribution':attr,'submitted_utc':datetime.now(timezone.utc).isoformat()}
            headers={'Content-Type':'text/x-python','X-Member':attr['member'],'X-Model':attr['model'],'X-Reasoning-Effort':attr['reasoning_effort'],'X-Hypothesis':f"{row['hypothesis']} {row['name']} independent IFJ iteration; train WF, frozen manifest"}
            for attempt in range(16):
                try:
                    receipt=req('/jobs',src,headers);job=receipt['job'];old['job']=job;break
                except urllib.error.HTTPError as e:
                    if e.code in (409,429):time.sleep(min(2+attempt*2,25));continue
                    old['client_error']={'type':'HTTPError','status':e.code};path.write_text(json.dumps(clean(old),indent=2));return row['name'],'submit-failed'
                except Exception as e:
                    old['client_error']={'type':type(e).__name__,'ambiguous_submit':True};path.write_text(json.dumps(clean(old),indent=2));return row['name'],'submit-ambiguous'
            else:
                old['client_error']={'type':'capacity-retries-exhausted'};path.write_text(json.dumps(clean(old),indent=2));return row['name'],'capacity-failed'
            # Do not persist the server's secret-bearing poll field.
            path.write_text(json.dumps(clean(old),indent=2)+'\n')
        deadline=time.monotonic()+1500
        while time.monotonic()<deadline:
            try:
                response=req('/jobs/'+job)
                status=(response.get('outcome') or {}).get('status')
                if status in ('completed','failed'):
                    old['response']=response;old['received_utc']=datetime.now(timezone.utc).isoformat();path.write_text(json.dumps(clean(old),indent=2)+'\n')
                    out=response.get('outcome',{});metrics=out.get('metrics',{})
                    return row['name'],status,metrics.get('pnl'),metrics.get('breach_penalty')
            except Exception:pass
            time.sleep(4)
        old['client_error']={'type':'poll-timeout','do_not_resubmit':True};path.write_text(json.dumps(clean(old),indent=2)+'\n');return row['name'],'poll-timeout'
    todo=[x for x in manifest['candidates'] if not a.only or x['name'] in a.only]
    with ThreadPoolExecutor(max_workers=a.workers) as executor:
        for future in as_completed([executor.submit(work,row) for row in todo]):print(json.dumps(future.result()),flush=True)
if __name__=='__main__':main()
