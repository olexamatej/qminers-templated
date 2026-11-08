"""Diagnostic replay (not a benchmark) of one R2 train WF scored window with full engine logs + instrumentation.

Writes to <out>/: trades.csv, book_deltas.csv, events.csv, run.jsonl (simulator logs), book.csv and fills.csv
(instrumentation), result.json, plain_result.json (uninstrumented, no logs) and summary.json.
book.csv: after each public callback; our_* exclude orders whose cancel was sent (proxy: a cancel-sent order
may still be live in the engine for 5 ms), ourall_* include them. Neither proves absence before a trade.
"""
import csv, hashlib, json, sys, time
from pathlib import Path
import numpy as np
LEAD = Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first')
sys.path.insert(0, str(LEAD / 'research/r2_information_first_20261107'))
from instrument import instrumented, analyse, config, FOLDS, TRAIN_END, DATA
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

def main(path, fold, out):
    assert 1 <= fold <= 5
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    fit_path = LEAD / 'experiments/runs/20261107T183344112005Z-a7af836057c5/folds' / str(fold) / 'fit.json'
    comparison = LEAD / 'experiments/runs/20261107T200419379116Z-856547763c07/folds' / str(fold) / 'fit.json'
    fit = json.loads(fit_path.read_text())
    other = json.loads(comparison.read_text())
    coef_max_delta = max(abs(a - b) for a, b in zip(fit['coef'], other['coef'], strict=True))
    intercept_delta = abs(fit['intercept'] - other['intercept'])
    assert coef_max_delta < 1e-12 and intercept_delta < 1e-12, 'FAIL: different fits'
    lo, hi = FOLDS[fold - 1]
    assert hi <= TRAIN_END
    out = Path(out); out.mkdir(parents=True, exist_ok=False)
    cfg = config().model_copy(update=dict(run_log_path=out / 'run.jsonl', book_delta_log_path=out / 'book_deltas.csv',
                                          event_log_path=out / 'events.csv', trade_log_path=out / 'trades.csv'))
    s = instrumented(path)()
    s.COEF = tuple(fit['coef']); s.INTERCEPT = fit['intercept']
    sim = ExchangeSimulator(s, cfg)
    t0 = time.time(); r = sim.run(LEAD / 'data/round2.csv', start_us=lo, end_us=hi); rt = time.time() - t0
    plain_strategy = load_strategy_from_file(path)
    plain_strategy.COEF = tuple(fit['coef']); plain_strategy.INTERCEPT = fit['intercept']
    plain_sim = ExchangeSimulator(plain_strategy, config())
    plain = plain_sim.run(LEAD / 'data/round2.csv', start_us=lo, end_us=hi)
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
    summ.update(fit_comparison_exact=fit['coef'] == other['coef'] and fit['intercept'] == other['intercept'], coef_max_delta=coef_max_delta, intercept_delta=intercept_delta, fit_path=str(fit_path), fit_sha256=hashlib.sha256(fit_path.read_bytes()).hexdigest(), coef=fit['coef'], intercept=fit['intercept'])
    (out / 'summary.json').write_text(json.dumps(summ, indent=1))
    assert summ['neutral'], 'FAIL: instrumentation changed result'
    assert sim.current_ts_us <= TRAIN_END and sim.last_event_us < hi
    print(json.dumps({k: summ[k] for k in ('fold', 'pnl', 'plain_pnl', 'neutral', 'engine_final_us', 'runtime_s')}))

if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]), sys.argv[3])
