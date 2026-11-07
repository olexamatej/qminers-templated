"""Authorized HTTP runner transport. Capability is runtime-only, never retained in receipts."""
import argparse
import hashlib
import json
from pathlib import Path
import urllib.request
from urllib.error import HTTPError

p=argparse.ArgumentParser()
p.add_argument('action',choices=['submit','poll'])
p.add_argument('name')
args=p.parse_args()
root=Path('experiments/r2-20261107-211500z-jump-risk')
evidence=Path('experiments/evidence/r2-jump-risk')/('http-'+args.name+'-20261107')
base=Path('/tmp/jump-runner-base').read_text().strip().rstrip('/')
if args.action=='submit':
    evidence.mkdir(parents=True,exist_ok=False)
    source=(root/'variants'/(args.name+'.py')).read_bytes()
    (evidence/'upload.py').write_bytes(source)
    meta={'member':'Dominik Huml','model':'gpt-6.1-sol','effort':'xhigh',
          'hypothesis':f'R2 jump risk {args.name}; causal HB25 prefix refit, directional flow>=507 edge1 vs TSL0 and same-time random-side control; expanding5 init.375 train only',
          'upload_sha256':hashlib.sha256(source).hexdigest(),'source':str(root/'variants'/(args.name+'.py'))}
    (evidence/'upload-metadata.json').write_text(json.dumps(meta,indent=2))
    req=urllib.request.Request(base+'/jobs',data=source,method='POST',headers={
        'Content-Type':'text/x-python','X-Member':meta['member'],'X-Model':meta['model'],
        'X-Reasoning-Effort':meta['effort'],'X-Hypothesis':meta['hypothesis']})
else:
    job=json.loads((evidence/'receipt.json').read_text())['job']
    req=urllib.request.Request(base+'/jobs/'+job)
try:
    with urllib.request.urlopen(req,timeout=40) as response:
        body=json.load(response)
        status=response.status
except HTTPError as e:
    body=json.load(e)
    status=e.code
if args.action=='submit':
    body.pop('poll',None)
    (evidence/'receipt.json').write_text(json.dumps({'http_status':status,**body},indent=2))
else:
    (evidence/'response.json').write_text(json.dumps(body,indent=2))
print(json.dumps({'http_status':status,'job':body.get('job'),'outcome':body.get('outcome'),
                  'top_keys':list(body)},ensure_ascii=False))
