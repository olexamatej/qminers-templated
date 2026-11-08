"""Build a reproducible quant data pack, using a market-only native replay.

    uv run python -m tools.profile_data --input data/round3.csv.gz

Default window: [0, 3600) seconds. Outputs are descriptive, not fitted signals.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import csv
import gzip
import json
import math
from pathlib import Path
import tempfile

import numpy as np
import pandas as pd

from dashboard.build_market import GridFeed, sha256
from simulator.simulator import ExchangeSimulator, SimulationConfig

HEADER = ['Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan']
EVENT_COLUMNS = ['event_index', 'timestamp_us', 'operation', 'order_id', 'side',
                 'quantity_lots', 'price_ticks', 'time_in_force']
ROOT = Path(__file__).resolve().parents[1]


def time_us(value):
    try:
        us = Decimal(str(value)) * 1_000_000
        if not us.is_finite() or us < 0 or us != us.to_integral_value():
            raise ValueError('Time must be nonnegative, finite and exact to microseconds')
        return int(us)
    except InvalidOperation as exc:
        raise ValueError('Invalid Time') from exc


def normalize(source, replay_path, event_path, end_us):
    """Stream a validated prefix; preserve row order and opaque order IDs.

    Cancel payload other than ID/time is intentionally ignored by the exchange.
    The first boundary row's timestamp is inspected, its payload is not parsed.
    """
    counts = Counter()
    previous = None
    first = last = None
    maximum_gap = 0
    opener = gzip.open if str(source).endswith('.gz') else open
    with opener(source, 'rt', encoding='utf-8-sig', newline='') as inp, \
            replay_path.open('w', newline='') as replay, \
            gzip.open(event_path, 'wt', encoding='utf-8', newline='') as events:
        reader = csv.DictReader(inp)
        if reader.fieldnames != HEADER:
            raise ValueError(f'Expected exact CSV header {HEADER}; got {reader.fieldnames}')
        rw, ew = csv.writer(replay), csv.writer(events)
        rw.writerow(HEADER)
        ew.writerow(EVENT_COLUMNS)
        for line, row in enumerate(reader, 2):
            try:
                t = time_us(row['Time'])
                if previous is not None and t < previous:
                    raise ValueError('Time is not sorted; sorting would change FIFO semantics')
                if t >= end_us:
                    break
                if None in row or any(v is None for v in row.values()):
                    raise ValueError('Wrong number of CSV fields')
                op, oid = row['Operation'], row['OrderId']
                if not oid:
                    raise ValueError('Empty OrderId')
                if op not in ('Insert', 'Cancel'):
                    raise ValueError(f'Unknown Operation {op!r}')
                side = quantity = price = tif = ''
                if op == 'Insert':
                    side, tif = row['Side'], row['Lifespan']
                    quantity, price = int(row['Volume']), int(row['Price'])
                    if side not in ('B', 'A') or tif not in ('G', 'F') or quantity <= 0:
                        raise ValueError('Insert requires side B/A, lifespan G/F, positive integer Volume')
                    counts[f'insert_{side}_{tif}'] += 1
                    counts['submitted_lots'] += quantity
                counts[op.lower()] += 1
                counts['events'] += 1
                if previous is not None:
                    counts['same_timestamp_pairs'] += t == previous
                    maximum_gap = max(maximum_gap, t - previous)
                first = t if first is None else first
                last = previous = t
                rw.writerow([f'{t // 1000000}.{t % 1000000:06d}', op, oid, side, quantity, price, tif])
                ew.writerow([counts['events'] - 1, t, op, oid, side, quantity, price, tif])
            except (ValueError, TypeError) as exc:
                raise ValueError(f'CSV line {line}: {exc}') from exc
    if not counts['events']:
        raise ValueError('No events before the requested end')
    return {**counts, 'first_timestamp_us': first, 'last_timestamp_us': last,
            'maximum_inter_event_gap_us': maximum_gap,
            'validation': 'strict prefix schema/types/time order; cancel payload ignored as in simulator'}


class ProfileFeed(GridFeed):
    """Reuse the dashboard's as-of grid/OFI semantics, add sampled L2 and OHLC."""

    def __init__(self):
        super().__init__(0)
        self.snapshot = None
        self.ohlc = []
        self.events = 0

    def _flush(self, until_us):
        while self.state is not None and self.next_us < until_us:
            before = len(self.rows)
            super()._flush(min(until_us, self.next_us + 1))
            row = self.rows[before]
            mid = row['mid']
            values = self.ohlc or ([mid] if math.isfinite(mid) else [])
            row.update(mid_open=values[0] if values else math.nan,
                       mid_high=max(values) if values else math.nan,
                       mid_low=min(values) if values else math.nan,
                       mid_close=values[-1] if values else math.nan,
                       events=self.events)
            for side, orders in [('bid', self.snapshot.bids), ('ask', self.snapshot.asks)]:
                levels = Counter()
                for order in orders:
                    levels[order.price] += order.quantity
                best = row[side]
                for offset in range(20):
                    price = best + (-offset if side == 'bid' else offset)
                    row[f'{side}_lots_{offset}'] = levels.get(price, 0) if math.isfinite(best) else math.nan
            self.ohlc = []
            self.events = 0

    def on_order_book_change(self, snapshot, trades):
        super().on_order_book_change(snapshot, trades)
        self.snapshot = snapshot
        self.events += 1
        mid = self.state['mid']
        if math.isfinite(mid):
            # Store OHLC only, so a high-activity second uses bounded memory.
            if not self.ohlc:
                self.ohlc = [mid, mid, mid, mid]
            else:
                self.ohlc = [self.ohlc[0], max(self.ohlc[1], mid), min(self.ohlc[2], mid), mid]


def features(frame):
    frame = frame.copy()
    valid = frame.mid.notna()
    frame['episode_id'] = (~valid | ~valid.shift(fill_value=False)).cumsum()
    frame['delta_mid_ticks'] = frame.groupby('episode_id').mid.diff()
    frame['log_return'] = np.log(frame.mid.where(frame.mid > 0)).groupby(frame.episode_id).diff()
    grouped = frame.groupby('episode_id', sort=False)
    frame['drawdown_ticks'] = frame.mid - grouped.mid.cummax()
    frame['runup_ticks'] = frame.mid - grouped.mid.cummin()
    for window in (10, 60):
        frame[f'rv_{window}s_ticks_per_sqrt_s'] = grouped.delta_mid_ticks.transform(
            lambda x: x.pow(2).rolling(window, min_periods=window).mean().pow(0.5))
        frame[f'abs_move_{window}s_ticks'] = grouped.delta_mid_ticks.transform(
            lambda x: x.abs().rolling(window, min_periods=window).sum())
    return frame


def dips(frame):
    """Non-overlapping peak/trough/recovery episodes on the sampled midpoint."""
    out = []
    for _, group in frame[frame.mid.notna()].groupby('episode_id', sort=False):
        rows = list(group[['t_s', 'mid']].itertuples(index=False, name=None))
        peak_t, peak = rows[0]
        trough_t, trough = peak_t, peak
        for t, mid in rows[1:]:
            if mid >= peak:
                if trough < peak:
                    out.append(dict(peak_s=peak_t, trough_s=trough_t, recovery_s=t,
                                    depth_ticks=peak - trough, decline_s=trough_t - peak_t,
                                    underwater_s=t - peak_t, recovered=True))
                peak_t, peak, trough_t, trough = t, mid, t, mid
            elif mid < trough:
                trough_t, trough = t, mid
        if trough < peak:
            out.append(dict(peak_s=peak_t, trough_s=trough_t, recovery_s=None,
                            depth_ticks=peak - trough, decline_s=trough_t - peak_t,
                            underwater_s=rows[-1][0] - peak_t, recovered=False))
    return pd.DataFrame(out, columns=['peak_s', 'trough_s', 'recovery_s', 'depth_ticks',
                                     'decline_s', 'underwater_s', 'recovered'])


def distribution(series):
    x = series.dropna()
    if x.empty:
        return {'count': 0}
    return dict(count=len(x), mean=float(x.mean()), std=float(x.std()) if len(x) > 1 else None,
                min=float(x.min()), p05=float(x.quantile(.05)), median=float(x.median()),
                p95=float(x.quantile(.95)), p99=float(x.quantile(.99)), max=float(x.max()))


def bars(frame):
    records = []
    for block, group in frame.groupby((frame.t_s - 1).floordiv(60)):
        delta = group.delta_mid_ticks
        valid = group.mid.dropna()
        records.append(dict(start_s=float(block * 60), end_s=float((block + 1) * 60),
                            samples=len(group), valid_samples=len(valid),
                            open=group.mid_open.iloc[0], high=group.mid_high.max(),
                            low=group.mid_low.min(), close=group.mid_close.iloc[-1],
                            realized_vol_ticks=float(np.sqrt(delta.pow(2).sum())) if delta.notna().any() else None,
                            mean_spread_ticks=group.spread.mean(), max_spread_ticks=group.spread.max(),
                            volume_lots=group.volume.sum(), signed_volume_lots=group.signed_volume.sum(),
                            trades=group.trades.sum(), events=group.events.sum(),
                            mean_visible_lots=(group.bid_visible + group.ask_visible).mean()))
    result = pd.DataFrame(records)
    result['realized_vol_ticks'] = pd.to_numeric(result['realized_vol_ticks'], errors='coerce')
    return result


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + '\n')


def build(source, out, start_s=0, end_s=3600, allow_python=False):
    source, out = Path(source).resolve(), Path(out).resolve()
    start_us, end_us = time_us(start_s), time_us(end_s)
    if end_us <= start_us:
        raise ValueError('end must be after start')
    backend = ExchangeSimulator.__module__
    if backend != 'simulator._engine_native' and not allow_python:
        raise RuntimeError('Native backend required: uv run --extra native python build_native.py')
    if out.exists():
        raise ValueError(f'Output directory already exists; choose a new --out-dir: {out}')
    # Hash before measuring; the source is never modified.
    source_hash = sha256(source)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.profile-', dir=out.parent) as staging:
        stage = Path(staging)
        replay = stage / 'replay.csv'
        quality = normalize(source, replay, stage / 'events.csv.gz', end_us)
        replay_hash = sha256(replay)
        feed = ProfileFeed()
        sim = ExchangeSimulator(feed, SimulationConfig(
            order_accept_delay_ms=5, public_depth=20, max_position=100,
            max_potential_position=1000, position_breach_penalty_per_second=10000))
        sim.run(replay)
        feed._flush(min(end_us - 1, quality['last_timestamp_us']) + 1)
        replay.unlink()
        frame = pd.DataFrame(feed.rows)
        if frame.empty:
            raise ValueError('Input has no complete one-second samples')
        # Compute trailing state from the prefix, then select the requested window.
        frame = features(frame)
        frame = frame[(frame.t_s * 1e6 >= start_us) & (frame.t_s * 1e6 < end_us)].copy()
        if frame.empty:
            raise ValueError('Requested window has no complete one-second samples')
        # Window drawdowns/dip episodes start at the first sample in this window.
        grouped = frame.groupby('episode_id')
        frame['drawdown_ticks'] = frame.mid - grouped.mid.cummax()
        frame['runup_ticks'] = frame.mid - grouped.mid.cummin()
        dip_table, minute = dips(frame), bars(frame)
        tables = {'grid_1s': frame, 'bars_60s': minute, 'dips': dip_table}
        schema = {}
        for name, table in tables.items():
            table.to_csv(stage / f'{name}.csv.gz', index=False, float_format='%.10g')
            schema[name] = {column: str(dtype) for column, dtype in table.dtypes.items()}
        # Typed, lossless numeric arrays complement portable CSV without a new dependency.
        np.savez_compressed(stage / 'grid_1s.npz', **{c: frame[c].to_numpy() for c in frame})
        delta = frame.delta_mid_ticks
        summary = {
            'samples': len(frame), 'missing_mid_samples': int(frame.mid.isna().sum()),
            'first_sample_s': float(frame.t_s.min()), 'last_sample_s': float(frame.t_s.max()),
            'mid_ticks': distribution(frame.mid), 'spread_ticks': distribution(frame.spread),
            'delta_mid_ticks': distribution(delta),
            'rv_10s_ticks_per_sqrt_s': distribution(frame.rv_10s_ticks_per_sqrt_s),
            'rv_60s_ticks_per_sqrt_s': distribution(frame.rv_60s_ticks_per_sqrt_s),
            'volume_lots_per_second': distribution(frame.volume),
            'events_per_second': distribution(frame.events),
            'visible_depth_lots': distribution(frame.bid_visible + frame.ask_visible),
            'imbalance': distribution(frame.imbalance),
            'max_drawdown_ticks': float(-frame.drawdown_ticks.min()) if frame.mid.notna().any() else None,
            'spread_one_tick_share_valid': float(frame.spread.dropna().eq(1).mean()) if frame.spread.notna().any() else None,
            'return_autocorrelation': {},
            'largest_dips': json.loads(dip_table.sort_values('depth_ticks', ascending=False).head(10).to_json(orient='records')),
            'largest_moves': json.loads(frame.assign(abs_move=delta.abs()).nlargest(10, 'abs_move')[
                ['t_s', 'delta_mid_ticks', 'spread', 'volume']].to_json(orient='records')),
        }
        for lag in (1, 5, 10, 30, 60):
            previous = delta.shift(lag).where(frame.episode_id.eq(frame.episode_id.shift(lag)))
            pairs = pd.concat([delta, previous], axis=1).dropna()
            corr = pairs.iloc[:, 0].corr(pairs.iloc[:, 1]) if len(pairs) > 2 and (pairs.std() > 0).all() else math.nan
            summary['return_autocorrelation'][str(lag)] = float(corr) if math.isfinite(corr) else None
        manifest = {
            'format_version': 1, 'created_utc': datetime.now(timezone.utc).isoformat(),
            'source': str(source), 'source_file_sha256': source_hash,
            'replay_prefix_csv_sha256': replay_hash, 'backend': backend,
            'window_us': [start_us, end_us], 'quality_prefix': quality,
            'sampling': 'state after all events <= t; counters/OHLC cover (t-1,t], first bucket includes origin; integer seconds; no EOF extrapolation',
            'prefix': 'Book and trailing features warm from time zero; events.csv.gz includes the entire replay prefix < end.',
            'units': 'Prices and moves: ticks; size: lots; time: seconds from tape origin or integer microseconds. No calendar/annualization assumed.',
            'volatility': 'sqrt(mean(delta_mid_ticks**2)) over complete trailing 10/60 one-second changes; units ticks/sqrt(second). Minute RV=sqrt(sum(delta**2)).',
            'depth': 'L2 quantities at offsets 0..19 ticks from each best; visible totals use simulator public_depth=20.',
            'missing': 'Empty book side => missing midpoint; no return, rolling window or drawdown crosses that gap.',
            'flow': 'volume=sum matched lots; signed_volume=buyer-initiated minus seller-initiated lots; trades=matches, not order IDs. OFI uses event-level Cont-Kukanov-Stoikov best-quote changes; see dashboard/build_market.py.',
            'log_return': 'log(mid[t]/mid[t-1]) on positive, consecutive midpoints; anonymized tick prices do not establish monetary returns.',
            'events': 'Public callbacks per bucket; each callback corresponds to a replay event. The first bucket includes the tape origin.',
            'dips': 'Non-overlapping sampled midpoint peak/trough/recovery episodes; gaps terminate episodes. Recovery is retrospective, never an online feature.',
            'limitations': ['Descriptive development data; no strategy PnL or evidence of predictive edge.',
                             'Sampled midpoint drawdowns can miss intrasecond extremes; event OHLC preserves intrasecond range.',
                             'Event counters in a final incomplete second are absent from the grid but retained in events.',
                             'Partial first/last minute bars retain sample counts; do not assume full-minute exposure.',
                             'One-second sampling can conceal short empty-book intervals.'],
            'source_hashes': {str(p.relative_to(ROOT)): sha256(p) for p in (
                Path(__file__), ROOT / 'dashboard/build_market.py', ROOT / 'simulator/simulator.py', ROOT / 'simulator/models.py')},
            'table_dtypes': schema,
            'events_schema': dict(zip(EVENT_COLUMNS, ['int64', 'int64', 'string', 'string', 'string?', 'int64?', 'int64?', 'string?'])),
        }
        write_json(stage / 'summary.json', summary)
        report = [
            '# Quant dátový prehľad', '',
            f'Zdroj: `{source.name}`; súbor SHA-256 `{source_hash}`.',
            f'Okno [{start_s}, {end_s}) s; backend `{backend}`. Iba popis dát, bez stratégie.', '',
            f'- Udalosti v replay prefixe: {quality["events"]:,}; snímky v okne: {len(frame):,}.',
            f'- Chýbajúci midpoint: {summary["missing_mid_samples"]}.',
            f'- Spread (ticks): {describe(summary["spread_ticks"])}.',
            f'- Volatilita 10 s (ticks/√s): {describe(summary["rv_10s_ticks_per_sqrt_s"])}.',
            f'- Najväčší sampled drawdown: {summary["max_drawdown_ticks"]} ticks.', '',
            '## Kde sa pozrieť', '',
            'Najväčšie dipy (recovery používa budúce dáta; otvorený dip končí na hranici okna/medzere):', '',
        ]
        for row in summary['largest_dips']:
            recovery = f'zotavenie {row["recovery_s"]} s' if row['recovered'] else 'bez zotavenia pred koncom epizódy'
            report.append(f'- Peak {row["peak_s"]} s → trough {row["trough_s"]} s: {row["depth_ticks"]} ticks; {recovery}; sledované pod peakom {row["underwater_s"]} s.')
        report += ['', 'Najväčšie sekundové pohyby:', '']
        for row in summary['largest_moves']:
            report.append(f'- {row["t_s"]} s: Δmid {row["delta_mid_ticks"]} ticks, spread {row["spread"]}, volume {row["volume"]} lots.')
        report += ['', 'Minúty s najvyššou realizovanou volatilitou (čiastočné minúty majú kratšie pokrytie):', '']
        for row in minute.nlargest(5, 'realized_vol_ticks').itertuples(index=False):
            report.append(f'- ({row.start_s:g}, {row.end_s:g}] s: RV {row.realized_vol_ticks:.3g} ticks, range {row.high - row.low:g} ticks, objem {row.volume_lots:g} lots, {row.samples} snímok.')
        report += ['', '## Ako má agent použiť pack', '',
                   'Začni summary.json a manifest.json. grid_1s.csv.gz / grid_1s.npz obsahujú L1/L2, event OHLC, flow, OFI, trailing volatilitu a drawdown; bars_60s.csv.gz ukazuje časové bloky. dips.csv.gz je retrospektívna diagnostika. events.csv.gz uchováva poradie udalostí aj prefix potrebný na knihu.', '',
                   'Vyššia volatilita, široký spread a nízka hĺbka sú miesta na preskúmanie execution/risk; samy nedokazujú obchodný edge. ACF je popisná. Prahy režimov nie sú fitované. Nové hypotézy over cez experiment.py na rovnakom expanding walk-forward pláne s baseline. Z packu nevyplýva autorizácia validation/test.', '',
                   '## Hranice interpretácie', '', *[f'- {x}' for x in manifest['limitations']], '']
        (stage / 'AGENT_REPORT.md').write_text('\n'.join(report))
        chart(frame, stage / 'overview.html')
        manifest['artifacts_sha256'] = {p.name: sha256(p) for p in sorted(stage.iterdir())}
        write_json(stage / 'manifest.json', manifest)
        # Publish only a complete pack; failed parsing/replay leaves no output directory.
        stage.rename(out)
    return summary


def describe(stats):
    if not stats['count']:
        return 'bez platných pozorovaní'
    return f'medián {stats["median"]:.4g}, p95 {stats["p95"]:.4g}, max {stats["max"]:.4g}'


def chart(frame, path):
    from plotly.subplots import make_subplots
    import plotly.graph_objects as go
    figure = make_subplots(rows=4, cols=1, shared_xaxes=True,
                          subplot_titles=['Midpoint / intrasecond range (ticks)', 'Drawdown (ticks)',
                                          'Trailing volatility (ticks/√s)', 'Spread (ticks) / volume (lots)'],
                          specs=[[{}], [{}], [{}], [{'secondary_y': True}]])
    for column, row in [('mid_high', 1), ('mid_low', 1), ('mid', 1), ('drawdown_ticks', 2),
                        ('rv_10s_ticks_per_sqrt_s', 3), ('rv_60s_ticks_per_sqrt_s', 3), ('spread', 4)]:
        figure.add_trace(go.Scatter(x=frame.t_s, y=frame[column], name=column, connectgaps=False), row=row, col=1)
    figure.add_trace(go.Bar(x=frame.t_s, y=frame.volume, name='volume_lots', opacity=.3), row=4, col=1, secondary_y=True)
    figure.update_layout(height=1000, title='Market-only quant data profile', template='plotly_white')
    figure.update_xaxes(title_text='Seconds from tape origin', row=4, col=1)
    figure.write_html(path, include_plotlyjs=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--input', type=Path, default=Path('data/round3.csv.gz'))
    parser.add_argument('--out-dir', type=Path, default=Path('data/quant/round3-train'))
    parser.add_argument('--start', default='0', help='First sample time in seconds; replay still starts at zero')
    parser.add_argument('--end', default='3600', help='Exclusive end in seconds (default: Round 3 train only)')
    parser.add_argument('--allow-python', action='store_true', help='Reference/parity checks only')
    args = parser.parse_args(argv)
    summary = build(args.input, args.out_dir, args.start, args.end, args.allow_python)
    print(json.dumps({'output': str(args.out_dir), 'samples': summary['samples'],
                      'max_drawdown_ticks': summary['max_drawdown_ticks']}, indent=2))


if __name__ == '__main__':
    main()
