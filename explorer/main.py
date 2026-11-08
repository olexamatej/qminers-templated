"""CLI entry point: load one simulator run from --log-dir and serve the Dash app."""

import argparse
from pathlib import Path

from dash import Dash, html

from explorer.callbacks import register_chart_sync_callback, register_selection_callback
from explorer.components.event_tables import build_event_log
from explorer.components.filters import build_filters
from explorer.components.orderbook_table import build_orderbook_table, format_orderbook
from explorer.components.pnl_chart import build_pnl_chart
from explorer.components.spread_chart import build_spread_chart
from explorer.components.topbar import build_topbar
from explorer.data.loader import load_view
from explorer.data.orderbook import get_book_at

EVENTS_PAGE_SIZE = 20


def parse_args() -> argparse.Namespace:
    """Parse the command line."""
    parser = argparse.ArgumentParser(description='Backtest explorer: inspect one exchange-simulator run')
    parser.add_argument(
        '--log-dir',
        type=Path,
        required=True,
        help='Directory the simulator wrote without --no-logs (the CSV logs, pnl.csv, result.json, metadata.json)',
    )
    parser.add_argument(
        '--port',
        type=int,
        default=8050,
        help='Port to run the dashboard on (default: 8050)',
    )
    parser.add_argument('--debug', action='store_true', help='Enable Dash debug mode and hot-reloading')
    return parser.parse_args()


def build_app(log_dir: Path) -> Dash:
    """Build the real app without opening a port (also used by consumer checks)."""
    view = load_view(log_dir)
    metadata, result = view['metadata'], view['result']
    deltas, events, trades = view['deltas'], view['events'], view['trades']
    best_quotes, pnl = view['best_quotes'], view['pnl']
    first_timestamp_us = view['origin_us']
    initial_book_rows = format_orderbook(get_book_at(deltas, first_timestamp_us))

    app = Dash(__name__)

    spread_graph, spread_fig = build_spread_chart(best_quotes, trades)
    pnl_graph, pnl_fig = build_pnl_chart(pnl)

    app.layout = html.Div(
        [
            html.Div(build_topbar(metadata, result['pnl'])),
            html.Div(
                [
                    html.Div(spread_graph, className='chart-container spread-panel'),
                    html.Div(build_orderbook_table(initial_book_rows), className='chart-container ladder-panel'),
                ],
                className='top-row',
            ),
            html.Div(
                [
                    html.Div(html.Div(pnl_graph, className='pnl-panel')),
                    html.Div(
                        [
                            build_filters(),
                            html.Div(build_event_log(events, EVENTS_PAGE_SIZE), className='event-log'),
                        ],
                        className='events-panel',
                    ),
                ],
                className='bottom-row',
            ),
        ],
        className='app-container',
    )

    register_selection_callback(app, events, deltas, EVENTS_PAGE_SIZE, first_timestamp_us)
    register_chart_sync_callback(app, best_quotes, pnl, trades, spread_fig, pnl_fig)

    return app


def main() -> None:
    """Load the run, build the page and serve it."""
    args = parse_args()
    build_app(args.log_dir).run(debug=args.debug, port=args.port, dev_tools_ui=args.debug)


if __name__ == '__main__':
    main()
