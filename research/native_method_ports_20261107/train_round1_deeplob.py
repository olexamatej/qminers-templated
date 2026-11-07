"""Fixed chronological Round 1 training; never consumes validation/test events.

Fit [8661, 4800000000) us; internal diagnostic [4800000000, 7200000000).
Purge resolved labels at boundaries. No diagnostic-driven checkpoint selection.
Uses the preserved architecture and optimizer unchanged, seed 1729, 60 epochs.
"""
from pathlib import Path
import hashlib
import json
import random
import sys
import time
import importlib.metadata

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from research.native_method_ports_20261107.original_sources.research import train_deeplob as old
from simulator.simulator import ExchangeSimulator, SimulationConfig

DATASET = '362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940'
FIT_END = 4_800_000_000
END = 7_200_000_000


def partition(examples):
    fit = [e for e in examples if e['decision_timestamp_us'] < FIT_END and e['label_timestamp_us'] < FIT_END]
    diagnostic = [e for e in examples if FIT_END <= e['decision_timestamp_us'] < END and e['label_timestamp_us'] < END]
    return fit, diagnostic


def main():
    started = time.monotonic()
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    data = ROOT / 'data/snapshots' / (DATASET + '.csv')
    assert hashlib.file_digest(data.open('rb'), 'sha256').hexdigest() == DATASET
    out = ROOT / 'research/native_method_ports_20261107/round1_training'
    out.mkdir(exist_ok=False)
    torch = old.torch
    assert torch is not None
    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(1)
    torch.set_default_dtype(torch.float64)
    torch.manual_seed(old.INITIAL_SEED)
    random.seed(old.INITIAL_SEED)
    collector = old.ObservationCollector()
    sim = ExchangeSimulator(collector, SimulationConfig(
        order_accept_delay_ms=5, public_depth=20, max_position=100,
        max_potential_position=1000, position_breach_penalty_per_second=10000,
        show_progress=False,
    ))
    sim.run(data, start_us=8661, end_us=END)
    assert sim.current_ts_us < END
    fit, diagnostic = partition(collector.examples)
    print('COLLECTION', len(fit), len(diagnostic), 'last_us', sim.current_ts_us, flush=True)
    normalization = old.fit_normalization(fit)
    deadband = old.choose_label_threshold(fit)
    labels = [old.return_label(e['return_ticks'], deadband) for e in fit]
    model = old.DeepLOBLiteTorch()
    fitting = old.train_model(model, fit, labels, normalization)
    params = old.export_parameters(model, normalization)
    parity = old.parity(model, params, old.fixed_normalized_input())
    assert parity['max_absolute_error'] < 1e-5
    metadata = dict(json.loads((ROOT / 'research/native_method_ports_20261107/original_sources/research/artifacts/deeplob_lite_model.json').read_text())['metadata'])
    for field in ('train_rows_inclusive', 'validation_rows_inclusive', 'withheld_private_rows_inclusive'):
        metadata.pop(field, None)
    metadata.update(data_sha256=DATASET, train_window_us=[8661, FIT_END],
                    internal_diagnostic_window_us=[FIT_END, END],
                    weights_sha256=hashlib.sha256(json.dumps(params, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest(),
                    train_deadband_ticks=deadband,
                    attribution={'member':'olexamatej','model':'gpt-6.1-sol','reasoning_effort':'medium'})
    evaluation = old.evaluate(model, params, diagnostic, normalization, deadband, fit)
    artifact = dict(metadata=metadata, parameters=params, fixed_normalized_input=old.fixed_normalized_input(), expected_native_logits=parity['native'])
    metrics = dict(protocol=metadata, fit_sample_counts={'train':len(fit),'internal_diagnostic':len(diagnostic)},
                   collection={'source_rows_replayed':collector.source_row,'last_replayed_timestamp_us':sim.current_ts_us,
                               'depth_rejections':collector.insufficient_depth_snapshots,'expired_labels':collector.past_deadline_count,
                               'purged_resolved_examples':len(collector.examples)-len(fit)-len(diagnostic)},
                   fitting=fitting, post_training_parity=parity, internal_diagnostic=evaluation,
                   environment={'python':sys.version,'torch':torch.__version__,
                                'packages':{d.metadata['Name']:d.version for d in importlib.metadata.distributions()}},
                   runtime_seconds=time.monotonic()-started)
    for name,value in [('deeplob_lite_model.json',artifact),('metrics.json',metrics)]:
        (out/name).write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')
    old.write_strategy(params, metadata, ROOT/'strategies/deeplob_lite.py')
    print('DIAGNOSTIC',json.dumps(evaluation),flush=True)
    print('WEIGHTS',metadata['weights_sha256'],flush=True)


if __name__ == '__main__':
    main()
