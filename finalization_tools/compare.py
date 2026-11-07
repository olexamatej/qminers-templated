"""Paired isolated-prefix actual CLI runner; final closed by default."""
import argparse
import json
from pathlib import Path
import sys
from finalization_tools.learn import h, ROOT


def compare(plan, segment, strategies, output, diagnostic=False):
    output=Path(output); output.mkdir(parents=True,exist_ok=False)
    if diagnostic:
        # Reuse observed CLI-parity and fill-quality mechanics from Plan05.
        sys.modules['harness']=h
        sys.path.insert(0,str(ROOT/'experiments/r0-20261107-114338z-l1-ofi'))
    runs=[]
    for strategy in strategies:
        runs.append(h.run(plan,segment,strategy,output,diagnostic=diagnostic,
                          baseline=str(runs[0]) if runs else None))
    result=[h.compare(runs[0],run) for run in runs[1:]]
    h.dump(output/'comparison.json',dict(runs=[str(r) for r in runs],comparisons=result,
        scope='Actual CLI; isolated cold ledger, prefix signal warmup, standard EOF drain. Different ladder/queue policy is whole-candidate effect.'))
    return output


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('plan'); p.add_argument('segment',choices=['train','validation1','validation2'])
    p.add_argument('output'); p.add_argument('--strategy',action='append',required=True)
    p.add_argument('--diagnostic',action='store_true')
    a=p.parse_args()
    if len(a.strategy)<2: p.error('Need baseline first and >=1 candidate')
    print(compare(a.plan,a.segment,a.strategy,a.output,a.diagnostic))

if __name__=='__main__': main()
