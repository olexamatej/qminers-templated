"""Single-writer batch upload with durable reservations before any external effect."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parent
HEADERS = {'X-Member':'Dominik Huml', 'X-Model':'gpt-6.1-sol', 'X-Reasoning-Effort':'high',
           'X-Hypothesis':'r2-20261107-212100z-thin-book-pnl: causal thin-side execution ablation',
           'Content-Type':'text/x-python'}


def request(url, data=None):
    req = urllib.request.Request(url, data=data, headers=HEADERS if data is not None else {})
    with urllib.request.urlopen(req, timeout=15) as response:
        return json.load(response)


def save(path, value):
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(value, indent=2)+'\n')
    temp.replace(path)


def submit(root, config, base, transport=request):
    path = root / 'receipts' / (config['name'] + '.json')
    path.parent.mkdir(exist_ok=True)
    if path.exists():
        prior = json.loads(path.read_text())
        if prior['sha256'] != config['sha256']:
            raise ValueError('Reserved name already identifies a different source')
        return prior
    source = (root / config['source']).read_bytes()
    if hashlib.sha256(source).hexdigest() != config['sha256']:
        raise ValueError('Source differs from frozen config')
    receipt = dict(config, state='reserved', reserved_utc=datetime.now(timezone.utc).isoformat())
    # Exclusive create makes a second writer stop before it can POST this name.
    with path.open('x') as stream:
        json.dump(receipt, stream)
    try:
        result = transport(base+'/jobs', source)
        receipt.update(state='accepted', job=result['job'])
    except urllib.error.HTTPError as error:
        receipt.update(state='rejected' if error.code in (400, 409, 413) else 'uncertain', http_code=error.code)
    except Exception as error:
        receipt.update(state='uncertain', error_type=error.__class__.__name__)
    save(path, receipt)
    return receipt


def poll(root, base, transport=request):
    output = root / 'results'
    output.mkdir(exist_ok=True)
    for path in sorted((root / 'receipts').glob('*.json')):
        receipt = json.loads(path.read_text())
        if receipt['state'] != 'accepted':
            print(receipt['name'], receipt['state'], flush=True)
            continue
        target = output / (receipt['name']+'.json')
        if target.exists() and json.loads(target.read_text()).get('outcome',{}).get('status') in ('completed','failed'):
            continue
        try:
            result = transport(base+'/jobs/'+receipt['job'])
            save(target, result)
            print(receipt['name'], result.get('outcome',{}).get('status'), flush=True)
        except Exception as error:
            print(receipt['name'], 'poll_error', error.__class__.__name__, flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('operation', choices=('health','submit','poll'))
    p.add_argument('--env', default='.env')
    args = p.parse_args()
    base = next(x.partition('=')[2].strip() for x in Path(args.env).read_text().splitlines() if x.startswith('RUNNER_URL=')).rstrip('/')
    if args.operation == 'health':
        print(json.dumps(request(base+'/health')))
    elif args.operation == 'submit':
        for config in json.loads((ROOT/'configs.json').read_text()):
            receipt = submit(ROOT, config, base)
            print(receipt['name'], receipt['state'], receipt.get('job'), flush=True)
    else:
        poll(ROOT, base)
        from reporting import report
        report(ROOT)


if __name__ == '__main__':
    main()
