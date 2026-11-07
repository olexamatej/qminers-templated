"""Plotly views over validated saved samples."""
import plotly.graph_objects as go

BASELINE_COLOR = '#ff7a00'
EOF_TEXT = ('Poslední bod na čase posledního market eventu obsahuje final_pnl VČETNĚ EOF doběhu. '
            'Jde o syntetické přiřazení pro shodu časových vzorků, nikoli čistě kauzální stav v tomto čase. '
            'Pending fills mohou doběhnout až do actual_end_us.')
SLICE_TEXT = ('Řez: poslední uložený vzorek ≤ každá hranice; změna PnL(t1) − PnL(t0), bez interpolace. '
              'Pokud před hranicí není vzorek, hodnota chybí. Konečný syntetický bod zahrnuje EOF doběh.')


def clock_label(seconds):
    minutes, seconds = divmod(round(seconds), 60)
    return f'{minutes}:{seconds:02d}'


def theme(figure, height=500, interval=None):
    figure.update_layout(template='plotly_white', paper_bgcolor='rgba(0,0,0,0)',
                         plot_bgcolor='#ffffff', font=dict(family='system-ui', size=12, color='#53616d'),
                         margin=dict(l=64, r=20, t=22, b=55), height=height,
                         hovermode='closest', separators=', ',
                         legend=dict(orientation='h', y=1.08, x=0), dragmode='zoom')
    figure.update_xaxes(showgrid=False, title_text='Čas pásky · min:ss', zeroline=False)
    figure.update_yaxes(gridcolor='#edf0f2', zerolinecolor='#d9dfe4', fixedrange=False,
                        tickformat=',.2~f', separatethousands=True)
    if interval:
        low, high = (value / 1e6 for value in interval)
        step = max(1, round((high - low) / 5))
        ticks = list(range(int(low) + 1, int(high) + 1, step))
        figure.update_xaxes(range=[low, high], tickmode='array', tickvals=ticks,
                            ticktext=[clock_label(t) for t in ticks])
    return figure


def line(figure, points, name, key='pnl', row=None, color='#58a6ff', dash='solid', width=1.6):
    trace = go.Scatter(x=[p['timestamp_us'] / 1e6 for p in points], y=[p[key] for p in points],
                       name=name, mode='lines', connectgaps=False,
                       line=dict(color=color, width=width, dash=dash, shape='hv'))
    if row:
        figure.add_trace(trace, row=row, col=1)
    else:
        figure.add_trace(trace)


def pnl_chart(logs, baseline_logs=None, interval=None, baseline_name='Baseline'):
    """Candidate PnL; the baseline is drawn first and wider so it stays visible as an orange halo."""
    figure = go.Figure()
    if baseline_logs and baseline_logs['status'] == 'ověřeno':
        line(figure, baseline_logs['pnl'], baseline_name, color=BASELINE_COLOR, width=2.6)
    line(figure, logs['pnl'], 'Kandidát', color='#287b87')
    figure.update_yaxes(title_text='PnL · tick·lot')
    if not interval and logs['pnl']:
        interval = (logs['pnl'][0]['timestamp_us'], logs['pnl'][-1]['timestamp_us'])
    return theme(figure, 400, interval), ''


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
    """One price axis; diagnostics never compete with the price view."""
    figure = go.Figure()
    points = market.points
    if candle:
        candles = mid_candles(points, int(candle))
        figure.add_trace(go.Candlestick(x=[p['t_s'] for p in candles], open=[p['open'] for p in candles],
                                       high=[p['high'] for p in candles], low=[p['low'] for p in candles],
                                       close=[p['close'] for p in candles], name='Mid',
                                       increasing_line_color='#287b87', decreasing_line_color='#929ca5',
                                       increasing_fillcolor='#287b87', decreasing_fillcolor='#ffffff'))
        figure.update_xaxes(rangeslider_visible=False)
    else:
        line(figure, points, 'Mid', key='mid', color='#287b87')
    message = ''
    if logs and logs['status'] == 'ověřeno':
        fills = [p for p in logs['fills'] if interval[0] <= p['timestamp_us'] < interval[1]]
        if len(fills) > 5000:
            message = 'Pro jednotlivé obchody přibliž graf; v rozsahu je více než 5 000 matchů.'
        else:
            for side, symbol, color in (('B', 'triangle-up', '#287b87'), ('A', 'triangle-down', '#b46d55')):
                selected = [p for p in fills if p['side'] == side]
                if selected:
                    figure.add_trace(go.Scatter(x=[p['timestamp_us'] / 1e6 for p in selected],
                                               y=[p['price'] for p in selected], mode='markers',
                                               name='Nákup' if side == 'B' else 'Prodej',
                                               marker=dict(symbol=symbol, color=color, size=8),
                                               customdata=[p['quantity'] for p in selected],
                                               hovertemplate='%{y} tick · %{customdata} lot<extra>%{fullData.name}</extra>'))
        if not fills:
            message = 'Vybraný běh nemá v tomto rozsahu žádné obchody.'
    figure.update_layout(showlegend=len(figure.data) > 1)
    figure.update_yaxes(title_text='Cena · ticks')
    # Include complete buckets at both edges when scaling the visible candles.
    bucket_us = int(candle or 1) * 1_000_000
    low = interval[0] // bucket_us * bucket_us
    high = (interval[1] + bucket_us - 1) // bucket_us * bucket_us
    prices = [p['mid'] for p in points if low <= p['timestamp_us'] < high and p['mid'] is not None]
    if logs and logs['status'] == 'ověřeno':
        prices += [p['price'] for p in logs['fills'] if interval[0] <= p['timestamp_us'] < interval[1]]
    if prices:
        padding = max(1, (max(prices) - min(prices)) * .08)
        figure.update_yaxes(range=[min(prices) - padding, max(prices) + padding])
    return theme(figure, 520, interval), message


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
