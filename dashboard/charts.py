"""Plotly views over validated saved samples."""
import math
import plotly.graph_objects as go
from plotly.subplots import make_subplots

EOF_TEXT = ('Poslední bod na čase posledního market eventu obsahuje final_pnl VČETNĚ EOF doběhu. '
            'Jde o syntetické přiřazení pro shodu časových vzorků, nikoli čistě kauzální stav v tomto čase. '
            'Pending fills mohou doběhnout až do actual_end_us.')
SLICE_TEXT = ('Řez: poslední uložený vzorek ≤ každá hranice; změna PnL(t1) − PnL(t0), bez interpolace. '
              'Pokud před hranicí není vzorek, hodnota chybí. Konečný syntetický bod zahrnuje EOF doběh.')


def theme(figure, height=500):
    figure.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)',
                         plot_bgcolor='#0d1117', font=dict(family='system-ui', size=12, color='#e6edf3'),
                         margin=dict(l=58, r=20, t=36, b=45), height=height,
                         hovermode='x unified', separators=', ', legend=dict(orientation='h', y=1.04),
                         dragmode='zoom')
    figure.update_xaxes(showgrid=False, title_text='Absolutní čas pásky [s]')
    figure.update_yaxes(gridcolor='#21262d', zerolinecolor='#30363d', fixedrange=False)
    return figure


def line(figure, points, name, key='pnl', row=None, color='#58a6ff', dash='solid'):
    trace = go.Scatter(x=[p['timestamp_us'] / 1e6 for p in points], y=[p[key] for p in points],
                       name=name, mode='lines', connectgaps=False,
                       line=dict(color=color, width=1.6, dash=dash, shape='hv'))
    if row:
        figure.add_trace(trace, row=row, col=1)
    else:
        figure.add_trace(trace)


def pnl_chart(logs, baseline_logs=None, interval=None):
    figure = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[.72, .28], vertical_spacing=.1)
    line(figure, logs['pnl'], 'Kandidát', row=1)
    message = ''
    if baseline_logs and baseline_logs['status'] == 'ověřeno':
        line(figure, baseline_logs['pnl'], 'Baseline', row=1, color='#8b949e', dash='dash')
        if [p['timestamp_us'] for p in logs['pnl']] == [p['timestamp_us'] for p in baseline_logs['pnl']]:
            points = [dict(timestamp_us=a['timestamp_us'], pnl=a['pnl'] - b['pnl'])
                      for a, b in zip(logs['pnl'], baseline_logs['pnl'])]
            line(figure, points, 'Δ proti baseline', row=2)
            figure.data[-1].fill = 'tozeroy'
        else:
            message = 'Časové vzorky se neshodují; rozdílový panel se nezobrazuje.'
    figure.update_yaxes(title_text='PnL [tick·lot]', row=1, col=1)
    figure.update_yaxes(title_text='Δ [tick·lot]', row=2, col=1)
    if interval:
        figure.add_vrect(x0=interval[0] / 1e6, x1=interval[1] / 1e6, fillcolor='#58a6ff', opacity=.08, line_width=0)
    return theme(figure, 390), message


def mid_candles(points, seconds):
    if seconds not in (30, 60, 300):
        raise ValueError('Candle bucket musí být 30, 60 nebo 300 s')
    buckets = {}
    for point in points:
        if point['mid'] is None:
            continue
        bucket = point['timestamp_us'] // (seconds * 1_000_000) * seconds
        buckets.setdefault(bucket, []).append(point['mid'])
    return [dict(t_s=t, open=v[0], high=max(v), low=min(v), close=v[-1], samples=len(v)) for t, v in sorted(buckets.items())]


def market_chart(market, dataset, interval, logs=None, baseline_logs=None, depth='visible', overlay=None, candle=None):
    rows = 6 if logs and logs['status'] == 'ověřeno' else 4
    titles = ['Cena · mid a bid–ask', 'Hloubka do 20 ticků' if depth == 'visible' else
              'Hloubka celé knihy' if depth == 'total' else 'Imbalance · množství na nejlepší ceně',
              'Spread [tick]', 'Imbalance · (bid_q − ask_q) / (bid_q + ask_q)']
    if rows == 6:
        titles += ['Pozice běhu [lot] · pásmo ±100', 'PnL běhu [tick·lot]']
    figure = make_subplots(rows=rows, cols=1, shared_xaxes=True, vertical_spacing=.045, subplot_titles=titles)
    points = market.points
    x = [p['timestamp_us'] / 1e6 for p in points]
    for key, color in (() if candle else (('bid', '#8b949e'), ('ask', '#8b949e'), ('mid', '#58a6ff'))):
        figure.add_trace(go.Scatter(x=x, y=[p[key] for p in points], mode='lines', name=key,
                                   line=dict(color=color, width=1 if key != 'mid' else 1.6),
                                   fill='tonexty' if key == 'ask' else None,
                                   fillcolor='rgba(139,148,158,.12)', connectgaps=False), row=1, col=1)
    if candle:
        candles = mid_candles(points, int(candle))
        figure.add_trace(go.Candlestick(x=[p['t_s'] for p in candles], open=[p['open'] for p in candles],
                                       high=[p['high'] for p in candles], low=[p['low'] for p in candles],
                                       close=[p['close'] for p in candles], name='OHLC vzorkovaného mid',
                                       increasing_line_color='#58a6ff', decreasing_line_color='#8b949e'), row=1, col=1)
        figure.update_xaxes(rangeslider_visible=False)
    if depth == 'imbalance':
        line(figure, points, 'Top-price imbalance', key='imbalance', row=2)
    else:
        suffix = 'visible' if depth == 'visible' else 'total'
        for side, sign, color in (('bid', 1, '#58a6ff'), ('ask', -1, '#8b949e')):
            figure.add_trace(go.Scatter(x=x, y=[None if p[f'{side}_{suffix}'] is None else sign * p[f'{side}_{suffix}'] for p in points],
                                       name=f'{side} hloubka', fill='tozeroy', mode='lines',
                                       line=dict(color=color, width=1), connectgaps=False), row=2, col=1)
    line(figure, points, 'Spread', key='spread', row=3)
    line(figure, points, 'Imbalance', key='imbalance', row=4)
    message = ''
    if rows == 6:
        fills = [p for p in logs['fills'] if interval[0] <= p['timestamp_us'] < interval[1]]
        if len(fills) > 5000:
            figure.add_trace(go.Histogram(x=[p['timestamp_us'] / 1e6 for p in fills], xbins=dict(size=1),
                                         name='Počet matchů / s'), row=5, col=1)
            message = 'Zoomni pro zobrazení jednotlivých fillů; histogram ukazuje počet matchů, ne objem.'
        else:
            for side, symbol, color in (('B', 'triangle-up', '#3fb950'), ('A', 'triangle-down', '#f85149')):
                selected = [p for p in fills if p['side'] == side]
                figure.add_trace(go.Scatter(x=[p['timestamp_us'] / 1e6 for p in selected], y=[p['price'] for p in selected],
                                           mode='markers', name='▲ nákup' if side == 'B' else '▼ prodej',
                                           marker=dict(symbol=symbol, color=color, size=[min(18, 6 + math.sqrt(p['quantity'])) for p in selected]),
                                           customdata=[[p['quantity'], p['timestamp_us']] for p in selected],
                                           hovertemplate='%{x}s · %{y} tick · %{customdata[0]} lot<br>%{customdata[1]} µs'), row=1, col=1)
        segment = overlay.request['segment'] if overlay else dataset['segments'][0]
        end = overlay.outcome['actual_end_us'] if overlay else segment['end_us']
        position = [{'timestamp_us': segment['start_us'], 'inventory': 0}, *logs['fills']]
        if position[-1]['timestamp_us'] < end:
            position.append(dict(timestamp_us=end, inventory=position[-1]['inventory']))
        line(figure, position, 'Pozice', key='inventory', row=5)
        figure.add_hrect(y0=-100, y1=100, fillcolor='#58a6ff', opacity=.06, line_width=0, row=5, col=1)
        line(figure, logs['pnl'], 'PnL běhu', row=6)
        if baseline_logs and baseline_logs['status'] == 'ověřeno':
            line(figure, baseline_logs['pnl'], 'Baseline PnL', row=6, color='#8b949e', dash='dash')
        if not fills:
            message = ('Běh nebyl v tomto řezu měřen.' if interval[1] <= segment['start_us'] or interval[0] > end else
                       'Běh v tomto řezu neobchodoval (0 matchů).')
    colors = ['#1f6feb', '#a371f7', '#d29922']
    for index, segment in enumerate(dataset['segments']):
        if segment['name'] == 'test' and not market.opening:
            continue
        figure.add_vrect(x0=segment['start_us'] / 1e6, x1=segment['end_us'] / 1e6,
                         fillcolor=colors[index], opacity=.07, line_width=0,
                         annotation_text=segment['name'], annotation_position='top left', row=1, col=1)
    figure.update_xaxes(range=[interval[0] / 1e6, interval[1] / 1e6])
    for row in range(1, rows):
        figure.update_xaxes(title_text=None, row=row, col=1)
    return theme(figure, 240 * rows), message


def market_stats(points, interval):
    selected = [p for p in points if interval[0] <= p['timestamp_us'] < interval[1]]
    def values(key):
        return [p[key] for p in selected if p[key] is not None]
    def mean(key):
        v = values(key)
        return sum(v) / len(v) if v else None
    mids = values('mid')
    return {'Počet bodů': len(selected), 'Délka [s]': (interval[1] - interval[0]) / 1e6,
            'Mid začátek': mids[0] if mids else None, 'Mid konec': mids[-1] if mids else None,
            'Mid min': min(mids) if mids else None, 'Mid max': max(mids) if mids else None,
            'Ø spread [tick]': mean('spread'), 'Ø bid do 20 ticků [lot]': mean('bid_visible'),
            'Ø ask do 20 ticků [lot]': mean('ask_visible'),
            'Body s chybějící quote/depth': sum(any(p[k] is None for k in ('mid', 'bid', 'ask', 'bid_visible', 'ask_visible')) for p in selected)}
