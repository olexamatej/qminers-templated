from pathlib import Path
import hashlib,json,subprocess
p=Path('sprint/betA')
def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
base=Path('sprint/lane2/both-w0.5-f1.py');receipt=json.loads(Path('sprint/lane2/both-w0.5-f1.receipt.json').read_text())
assert digest(base)==receipt['source_sha256']
record=dict(root=subprocess.check_output(['git','rev-parse','--show-toplevel'],text=True).strip(),branch=subprocess.check_output(['git','branch','--show-current'],text=True).strip(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),baseline=str(base),baseline_sha256=digest(base),data='data/round3_train.csv',train_sha256=digest('data/round3_train.csv'),attribution={'member':'Dominik Huml','model':'gpt-6.1-sol','effort':'high'})
(p/'provenance.json').write_text(json.dumps(record,indent=2))
print(json.dumps(record,indent=2))
