"""Byte-preserved train prefix; inspect only Time at the reserve boundary."""
import argparse
import hashlib
import json
from pathlib import Path

EXPECTED='88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'

def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()

def prepare(source,destination):
    assert sha(source)==EXPECTED
    count=0;previous=-1;first=None
    with Path(source).open('rb') as stream,Path(destination).open('xb') as target:
        header=next(stream);assert header.strip()==b'Time,Operation,OrderId,Side,Volume,Price,Lifespan';target.write(header)
        for line in stream:
            time=round(float(line.split(b',',1)[0])*1_000_000)
            if time>=3_600_000_000:break
            assert time>=67 and time>=previous
            target.write(line);first=time if first is None else first;previous=time;count+=1
    assert count==1_313_720 and first==67 and previous==3_599_997_532
    return dict(source_sha256=EXPECTED,prefix_sha256=sha(destination),events=count,first_us=first,last_us=previous,
        train_end_exclusive_us=3_600_000_000,excluded_economic_rows_parsed=0,source_path=str(source),prefix_path=str(destination))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--out',required=True);p.add_argument('--receipt',required=True);a=p.parse_args()
    result=prepare(a.source,a.out);Path(a.receipt).write_text(json.dumps(result,indent=2));print(json.dumps(result))
