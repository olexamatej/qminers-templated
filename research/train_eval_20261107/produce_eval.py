"""Produce FIFO-checked market-only EVAL inputs, stopping before reserved TEST."""

import csv
import gzip
import importlib.util
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def main():
    spec = importlib.util.spec_from_file_location('eval_causal_producer', ROOT / 'research/round1_execution_20261107/causal.py')
    producer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(producer)
    assert producer.ExchangeSimulator.__module__ == 'simulator._engine_native'
    start, end = 7200000000, 9600000000
    producer.TRAIN_START, producer.TRAIN_END = start, end
    manifest = json.loads((ROOT / 'experiments/datasets' / (producer.DATASET + '.json')).read_text())
    segment = next(s for s in manifest['segments'] if s['name'] == 'validation')
    assert (segment['start_us'], segment['end_us']) == (start, end)
    assert next(s for s in manifest['segments'] if s['name'] == 'test')['start_us'] == end
    out = ROOT / 'logs/train-eval-20261107'
    out.mkdir(parents=True, exist_ok=True)
    records = out / 'eval-prefix-d04.csv.gz'
    original_reference = producer.Reference
    started = time.monotonic()
    with gzip.open(records, 'xt', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['event_index', 'timestamp_us', 'operation', 'order_id', 'side', 'volume', 'order_type', 'matches'])

        class EnrichedReference(original_reference):
            sequence = 0

            def apply(self, event):
                expected = super().apply(event)
                self.sequence += 1
                insert = event.operation == producer.MarketOperation.INSERT
                writer.writerow([self.sequence, event.timestamp_us, event.operation.value, event.order_id,
                                 event.side.value if insert else '', event.volume if insert else '',
                                 ('F' if event.order_type == producer.OrderType.IOC else 'G') if insert else '',
                                 json.dumps([[tr[3], tr[4], tr[2]] for tr in expected], separators=(',', ':'))])
                return expected

        producer.Reference = EnrichedReference
        summary = producer.extract(ROOT / 'data/round1.csv.gz', out / 'd02-eval',
                                   start_us=start, end_us=end, expected_rows=882283)
    assert summary['receipt']['excluded_economic_rows_parsed'] == 0
    assert summary['receipt']['train_rows'] == 882283
    assert summary['receipt']['last_included_timestamp_us'] < end
    receipt = {'schema': 'train-eval-market-inputs-v1', 'status': 'completed', 'dataset': producer.DATASET,
               'split': 'eval', 'runner_split_name': 'validation', 'interval_us': [start, end],
               'producer_source': 'research/round1_execution_20261107/causal.py',
               'producer_sha256': producer.hashlib.sha256((ROOT / 'research/round1_execution_20261107/causal.py').read_bytes()).hexdigest(),
               'adapter_sha256': producer.hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               'backend': producer.ExchangeSimulator.__module__, 'prefix_reconstructed': True,
               'summary': summary, 'd04_prefix_records': {'path': str(records), 'sha256': producer.hashlib.file_digest(records.open('rb'), 'sha256').hexdigest()},
               'runtime_seconds': time.monotonic() - started}
    target = ROOT / 'research/train_eval_20261107/eval-market-inputs.json'
    with target.open('x') as stream:
        json.dump(receipt, stream, indent=2, allow_nan=False)
        stream.write('\n')
    print('Completed eval inputs; no TEST economic payload parsed', flush=True)


if __name__ == '__main__':
    main()
