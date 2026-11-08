"""Continuous full-tape replay of the frozen selected HB5 configuration; no fit."""
import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path
import shutil
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import (ROOT, HERE, HASH, SOURCE, digest, save, resolve_attribution,
                 environment, git_state, ExchangeSimulator, SimulationConfig,
                 load_strategy_from_file)
import json


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--data', type=Path, required=True)
    args = ap.parse_args()
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    assert digest(args.data) == HASH
    selected_path = HERE / 'selected_configuration.json'
    selected = json.loads(selected_path.read_text())
    assert digest(SOURCE) == selected['strategy_sha256']
    out = HERE / 'runs' / ('full-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    out.mkdir()
    shutil.copy2(SOURCE, out / 'strategy.py')
    shutil.copy2(selected_path, out / 'selected_configuration.json')
    cfg = SimulationConfig.model_validate(selected['simulator'])
    request = {'attribution': resolve_attribution(ROOT).model_dump(), 'git': git_state(ROOT),
               'environment': environment(), 'data_sha256': HASH, 'data': str(args.data.resolve()),
               'strategy_sha256': digest(SOURCE), 'selected_configuration_sha256': digest(selected_path),
               'config': cfg.model_dump(mode='json'), 'window_us': [0, 12_000_000_000],
               'state': 'one continuous account, feature, order and online-calibration state; no resets',
               'fit': 'none; reuse frozen selected coefficients fitted on development',
               'interpretation': 'exposed full-tape replay including fit data; not OOS',
               'engine': ExchangeSimulator.__module__, 'started_utc': datetime.now(timezone.utc).isoformat()}
    save(out / 'request.json', request)
    (out / 'command.txt').write_text('OPENBLAS_NUM_THREADS=1 .venv/bin/python ' + ' '.join(sys.argv) + '\n')
    strategy = load_strategy_from_file(out / 'strategy.py')
    for key, value in selected['parameters'].items():
        setattr(strategy, key, tuple(value) if key == 'COEF' else value)
    public, private = strategy.on_order_book_change, strategy.on_private_order_update
    state = {'time': 0, 'inventory': 0, 'area': 0, 'max': 0, 'next_sample': 0, 'next_progress': 2400_000_000}
    inventory = [(0, 0)]
    def observe(t):
        state['area'] += abs(state['inventory']) * (t - state['time'])
        state['time'] = t
        state['inventory'] = strategy.inv
        state['max'] = max(state['max'], abs(strategy.inv))
    def on_public(snapshot, trades):
        public(snapshot, trades)
        t = snapshot.timestamp_us
        if t >= state['next_sample']:
            inventory.append((t, strategy.inv))
            state['next_sample'] = t + 1_000_000
        if t >= state['next_progress']:
            print(f'Replayed through {t / 1e6:.1f}s', flush=True)
            state['next_progress'] += 2400_000_000
    def on_private(event):
        private(event)
        observe(event.timestamp_us)
    strategy.on_order_book_change = on_public
    strategy.on_private_order_update = on_private
    sim = ExchangeSimulator(strategy, cfg)
    started = time.monotonic()
    try:
        result = sim.run(args.data, start_us=0, end_us=12_000_000_000)
        assert sim.measured_events == 4_411_336, f'Incomplete tape: {sim.measured_events}'
        assert sim.last_event_us == 11_999_999_025
        assert result.inventory == strategy.inv
        observe(sim.current_ts_us)
        inventory.append((sim.current_ts_us, strategy.inv))
        curve = [(0, 0.)] + sim.pnl_curve(result.pnl)
        peak = dd = 0.
        for _, value in curve:
            peak = max(peak, value)
            dd = max(dd, peak - value)
        metrics = {**result.model_dump(mode='json'), 'pnl_per_second': result.pnl / 12000,
                   'max_drawdown_1s': dd, 'max_abs_inventory': state['max'],
                   'mean_abs_inventory': state['area'] / sim.current_ts_us,
                   'measured_events': sim.measured_events, 'last_market_us': sim.last_event_us,
                   'terminal_us': sim.current_ts_us, 'runtime_s': time.monotonic() - started,
                   'stats': strategy.stats()}
        save(out / 'result.json', result.model_dump(mode='json'))
        save(out / 'metadata.json', {'config': request['config'], 'window_us': request['window_us'],
                                     'measured_events': sim.measured_events, 'last_market_us': sim.last_event_us,
                                     'terminal_us': sim.current_ts_us})
        save(out / 'outcome.json', {'status': 'completed', 'exit_code': 0, 'metrics': metrics})
        for name, header, rows in (('pnl.csv', ('timestamp_us', 'pnl'), curve),
                                  ('inventory.csv', ('timestamp_us', 'inventory'), inventory)):
            with (out / name).open('w') as f:
                writer = csv.writer(f)
                writer.writerow(header)
                writer.writerows(rows)
        from plotly.subplots import make_subplots
        import plotly.graph_objects as go
        fig = make_subplots(rows=2, cols=1, subplot_titles=('Continuous full-tape PnL', 'Inventory'))
        for row, values, label in ((1, curve, 'PnL'), (2, inventory, 'Inventory')):
            fig.add_trace(go.Scatter(x=[t/1e6 for t,v in values], y=[v for t,v in values], name=label), row=row, col=1)
        fig.update_xaxes(title_text='Simulation seconds')
        fig.write_html(out / 'curves.html', include_plotlyjs='cdn')
        print(json.dumps({'directory': str(out), **metrics}, indent=2), flush=True)
    except Exception as exc:
        save(out / 'failure.json', {'exit_code': 1, 'error': repr(exc), 'runtime_s': time.monotonic()-started})
        raise

if __name__ == '__main__':
    main()
