"""Train-only L1-depth sizing; local helper, never imported by submission."""
import argparse
import hashlib
import json
import statistics
from pathlib import Path
from simulator.models import OrderBookSnapshot
from simulator.strategy import BaseStrategy
from simulator.simulator import ExchangeSimulator, SimulationConfig
import csv
import tempfile


def sizes(depths,cap=5):
    if not depths or cap<1:
        raise ValueError('nonempty train depth and positive cap required')
    median=statistics.median(depths)
    return dict(median_best_depth=median,rounding='floor then max(1,min(5,q)); hard capacity applied online',
                fractions=[0.01,0.025,0.05],quantities=[1]+[max(1,min(cap,int(median*f))) for f in (0.01,0.025,0.05)],cap=cap)

class DepthCollector(BaseStrategy):
    def __init__(self,start):
        super().__init__();self.start=start;self.depths=[]
    def on_order_book_change(self,snapshot,trades):
        if snapshot.timestamp_us<self.start:return
        for orders in (snapshot.bids,snapshot.asks):
            if orders:
                self.depths.append(sum(o.quantity for o in orders if o.price==orders[0].price and o.owner=='market'))
    def on_private_order_update(self,event):pass


def main():
    parser=argparse.ArgumentParser();parser.add_argument('plan');parser.add_argument('data');parser.add_argument('output')
    args=parser.parse_args();plan=json.loads(Path(args.plan).read_text());data=Path(args.data)
    if hashlib.sha256(data.read_bytes()).hexdigest()!=plan['data']['csv_sha256']:raise ValueError('data hash mismatch')
    train=plan['windows']['train'];collector=DepthCollector(train['start_us'])
    with tempfile.TemporaryDirectory() as tmp:
        prefix=Path(tmp)/'train.csv'
        with data.open() as src,prefix.open('w') as dst:
            reader=csv.DictReader(src);writer=csv.DictWriter(dst,fieldnames=reader.fieldnames);writer.writeheader()
            for row in reader:
                if round(float(row['Time'])*1000000)>train['end_us']:break
                writer.writerow(row)
        engine=ExchangeSimulator(collector,SimulationConfig(order_accept_delay_ms=5,public_depth=20,max_position=100,
            max_potential_position=1000,position_breach_penalty_per_second=10000))
        engine.run(prefix)
    out=Path(args.output);out.mkdir(parents=True,exist_ok=False)
    result=sizes(collector.depths);result.update(window=train,data_sha256=plan['data']['csv_sha256'],
        samples=len(collector.depths),sampling='event-weighted; each available side aggregated at market best; no orders')
    (out/'calibration.json').write_text(json.dumps(result,indent=2)+'\n')
    source=(Path(__file__).parent/'strategy.py').read_text()
    for index,q in enumerate(result['quantities']):
        (out/f'variant-{index}-q{q}.py').write_text(source.replace('self.order_quantity = 1',f'self.order_quantity = {q}'))

if __name__=='__main__':main()
