"""Readers of the simulator's CSV logs, PnL curve, result and run metadata."""

import json
from pathlib import Path
from typing import Any

import pandas as pd


def load_data(log_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load book_deltas.csv, events.csv and trades.csv from `log_dir`.

    Columns per file:
      book_deltas.csv: timestamp_us, side, price, owner, qty_diff
      events.csv:      timestamp_us, source, operation, order_id, side, price, quantity
      trades.csv:      timestamp_us, price, taker_side, quantity, taker_order_id,
                       maker_order_id, taker_owner, maker_owner

    Returns:
        The (deltas, events, trades) frames.
    """
    deltas = pd.read_csv(log_dir / 'book_deltas.csv', dtype={'timestamp_us': 'int64'})
    events = pd.read_csv(log_dir / 'events.csv', dtype={'timestamp_us': 'int64'})
    trades = pd.read_csv(log_dir / 'trades.csv', dtype={'timestamp_us': 'int64'})
    return deltas, events, trades


def merge_trades_into_events(events: pd.DataFrame, trades: pd.DataFrame) -> pd.DataFrame:
    """Fold the trades into the event log as rows with operation 'trade'.

    A trade row takes the taker's order id and owner as `order_id` and
    `source`, the book side the taker hit as `side` (the flip of `taker_side`),
    and carries `maker_order_id` and `maker_owner` in two extra columns that are
    empty on every other row.

    Returns:
        The combined, unsorted frame.
    """
    maker_side = trades['taker_side'].map({'A': 'B', 'B': 'A'})
    trade_events = pd.DataFrame(
        {
            'timestamp_us': trades['timestamp_us'],
            'source': trades['taker_owner'],
            'operation': 'trade',
            'order_id': trades['taker_order_id'],
            'side': maker_side,
            'price': trades['price'],
            'quantity': trades['quantity'],
            'maker_order_id': trades['maker_order_id'],
            'maker_owner': trades['maker_owner'],
        }
    )

    events = events.copy()
    events['maker_order_id'] = ''
    events['maker_owner'] = ''

    columns = [
        'timestamp_us',
        'source',
        'operation',
        'order_id',
        'side',
        'price',
        'quantity',
        'maker_order_id',
        'maker_owner',
    ]
    merged = pd.concat([events, trade_events], ignore_index=True)[columns]
    merged = merged.astype({'source': 'category', 'side': 'category', 'operation': 'category'})
    return merged


def load_result(log_dir: Path) -> dict[str, Any]:
    """Load result.json from `log_dir`: the simulator's final figures, `pnl` among them."""
    with (log_dir / 'result.json').open() as file:
        return json.load(file)


def load_pnl(log_dir: Path) -> pd.DataFrame:
    """Load pnl.csv from `log_dir`: the simulator's mark-to-market PnL, sampled every second.

    Returns:
        A frame with `elapsed_s` (seconds since the backtest's first event, the
        charts' clock) and `pnl` columns.
    """
    return pd.read_csv(log_dir / 'pnl.csv')


def load_metadata(log_dir: Path) -> dict[str, Any]:
    """Load metadata.json from `log_dir`: who ran what, with which data and settings."""
    with (log_dir / 'metadata.json').open() as file:
        metadata = json.load(file)
    if 'account_mode' in metadata:
        # Adapt immutable runner receipts here, including already archived runs.
        request_path = log_dir / 'request.json'
        if not request_path.exists():
            request_path = Path(metadata['request'])
        with request_path.open() as stream:
            request = json.load(stream)
        outcome_path = log_dir / 'worker_result.json'
        if not outcome_path.exists():
            outcome_path = log_dir / 'outcome.json'
        with outcome_path.open() as stream:
            outcome = json.load(stream)
        config = outcome['execution_config']
        metadata.update(trader='experiment runner', trader_class=outcome['strategy_class'],
                        data_file=request['dataset']['original_path'],
                        latency=config['order_accept_delay_ms'] / 1000,
                        position_limit=config['max_position'],
                        time_origin_us=request['segment']['start_us'])
    return metadata


def load_view(log_dir: Path) -> dict[str, Any]:
    """Prepare one clock for charts/clicks while retaining the book's causal prefix."""
    from explorer.data.clock import elapsed_seconds
    from explorer.data.orderbook import build_best_quotes

    metadata = load_metadata(log_dir)
    deltas, events, trades = load_data(log_dir)
    deltas = deltas.sort_values('timestamp_us', kind='stable').reset_index(drop=True)
    trades = trades.sort_values('timestamp_us', kind='stable').reset_index(drop=True)
    events = merge_trades_into_events(events, trades).sort_values('timestamp_us', kind='stable').reset_index(drop=True)
    quotes = build_best_quotes(deltas)
    if quotes.empty:
        raise ValueError('No book deltas available to display; use a run with full market logs')
    origin = int(metadata.get('time_origin_us', quotes['timestamp_us'].iloc[0]))
    if 'time_origin_us' in metadata:
        prefix = quotes.loc[quotes['timestamp_us'] <= origin].tail(1).copy()
        prefix['timestamp_us'] = origin
        quotes = pd.concat([prefix, quotes.loc[quotes['timestamp_us'] > origin]], ignore_index=True)
        trades = trades.loc[trades['timestamp_us'] >= origin].copy()
        events = events.loc[events['timestamp_us'] >= origin].copy()
    quotes['elapsed_s'] = elapsed_seconds(quotes['timestamp_us'], origin)
    trades['elapsed_s'] = elapsed_seconds(trades['timestamp_us'], origin)
    pnl = load_pnl(log_dir)
    if 'timestamp_us' in pnl:
        pnl['elapsed_s'] = elapsed_seconds(pnl['timestamp_us'], origin)
    return dict(metadata=metadata, result=load_result(log_dir), deltas=deltas, events=events,
                trades=trades, best_quotes=quotes, pnl=pnl, origin_us=origin)
