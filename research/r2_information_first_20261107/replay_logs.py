"""Diagnostic replay (not a benchmark) of one R2 train WF scored window with full engine logs + instrumentation.

Writes to <out>/: trades.csv, book_deltas.csv, events.csv, run.jsonl (simulator logs), book.csv and fills.csv
(instrumentation), result.json, plain_result.json (uninstrumented, no logs) and summary.json.
book.csv: after each public callback; our_* exclude orders whose cancel was sent (proxy: a cancel-sent order
may still be live in the engine for 5 ms), ourall_* include them. Neither proves absence before a trade.
"""
import csv, json, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from instrument import instrumented, analyse, config, FOLDS, TRAIN_END, DATA
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

def main(path, fold, out):
    lo, hi = FOLDS[fold - 1]
    assert hi <= TRAIN_END
    out = Path(out); out.mkdir(parents=True, exist_ok=False)
    cfg = config().model_copy(update=dict(run_log_path=out / 'run.jsonl', book_delta_log_path=out / 'book_deltas.csv',
                                          event_log_path=out / 'events.csv', trade_log_path=out / 'trades.csv'))
    s = instrumented(path)()
    sim = ExchangeSimulator(s, cfg)
    t0 = time.time(); r = sim.run(DATA, start_us=lo, end_us=hi); rt = time.time() - t0
    plain_sim = ExchangeSimulator(load_strategy_from_file(path), config())
    plain = plain_sim.run(DATA, start_us=lo, end_us=hi)
    (out / 'result.json').write_text(json.dumps(r.model_dump(), indent=1))
    (out / 'plain_result.json').write_text(json.dumps(plain.model_dump(), indent=1))
    with (out / 'book.csv').open('w', newline='') as f:
        w = csv.writer(f); w.writerow(('t_us', 'b1', 'a1', 'inv', 'our_bid', 'our_ask', 'ourall_bid', 'ourall_ask'))
        w.writerows(np.frombuffer(s.r_book, dtype=np.float64).reshape(-1, 8).astype(np.int64).tolist())
    with (out / 'fills.csv').open('w', newline='') as f:
        w = csv.writer(f); w.writerow(('t_us', 'sign', 'price', 'qty', 'kind', 'inv_before', 'pred', 'b1', 'a1'))
        w.writerows(np.frombuffer(s.r_fill, dtype=np.float64).reshape(-1, 9).tolist())
    summ = analyse(s, r, plain, lo, hi)
    summ.update(fold=fold, strategy=path, start_us=lo, end_us_exclusive=hi, engine_final_us=sim.current_ts_us,
                last_market_event_us=sim.last_event_us, measured_events=sim.measured_events,
                backend=ExchangeSimulator.__module__, runtime_s=round(rt, 2))
    (out / 'summary.json').write_text(json.dumps(summ, indent=1))
    print(json.dumps({k: summ[k] for k in ('fold', 'pnl', 'plain_pnl', 'neutral', 'engine_final_us', 'runtime_s')}))

if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]), sys.argv[3])
