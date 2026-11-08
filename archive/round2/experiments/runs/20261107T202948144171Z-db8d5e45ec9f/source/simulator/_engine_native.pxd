from simulator._models_native cimport LiveOrder, MarketEvent, OrderBookSnapshot
cdef object _BUY, _SELL, _LIMIT, _IOC, _FILL_STATUSES, _INFO, _DEBUG, _json_string
cdef object _INSERT, _CANCEL
cdef dict _SIDE_BY_VALUE
cdef class RunLogger:
    cdef dict __dict__
    cdef dict _native_instance_dict
    cdef public object _path, _file, _seq, min_level
    cdef public bint _debug_enabled
    cpdef bint should_log(self, level)
    cpdef open(self)
    cpdef close(self)

    cdef bint _core_should_log(self, level)
    cdef _core_open(self)
    cdef _core_close(self)
cdef class _PriceLevel:
    cdef dict __dict__
    cdef dict _native_instance_dict
    cdef public object queue
    cdef public object views
    cpdef drop_view(self, view)
    cpdef replace_view(self, old_view, new_view)

    cdef _core_drop_view(self, view)
    cdef _core_replace_view(self, old_view, new_view)
cdef class OrderBook:
    cdef dict __dict__
    cdef dict _native_instance_dict
    cdef public list _ask_prices
    cdef public dict _asks
    cdef public list _bid_prices
    cdef public dict _bids
    cdef public dict _orders
    cdef public dict _user_quantity
    cdef public object ask_version
    cdef public object bid_version
    cpdef LiveOrder get(self, order_id)
    cpdef insert(self, LiveOrder order)
    cpdef LiveOrder remove(self, order_id)
    cpdef reduce_quantity(self, LiveOrder order, amount)
    cpdef _bump_version(self, side)
    cpdef visible_views(self, side, depth)
    cpdef resting_user_quantity(self, side)

    cdef LiveOrder _core_get(self, order_id)
    cdef _core_insert(self, LiveOrder order)
    cdef LiveOrder _core_remove(self, order_id)
    cdef _core_reduce_quantity(self, LiveOrder order, amount)
    cdef _core_bump_version(self, side)
    cdef _core_visible_views(self, side, depth)
    cdef _core_resting_user_quantity(self, side)
cdef class ExchangeSimulator:
    cdef dict __dict__
    cdef dict _native_instance_dict
    cdef public object _native_callbacks
    cdef public object _native_public_callback
    cdef public object _native_on_top
    cdef public object _native_original_on_top
    cdef public object _native_bid_version
    cdef public object _native_ask_version
    cdef public object _native_depth
    cdef public bint _native_market_only
    cdef public object _native_inventory_level, _native_inventory_since
    cdef public LiveOrder _native_bid
    cdef public LiveOrder _native_ask
    cdef public object _abs_inventory_time_us
    cdef public object _accept_delay_us
    cdef public object _breach_penalty
    cdef public object _cash
    cdef public object _delta_logger
    cdef public object _event_logger
    cdef public object _filled_order_ids
    cdef public object _inventory
    cdef public object _last_event_us
    cdef public object measured_events
    cdef public object _last_trade_price
    cdef public object _log_deltas
    cdef public object _log_events
    cdef public object _log_run
    cdef public object _log_trades
    cdef public RunLogger _logger
    cdef public object _max_position
    cdef public object _next_pnl_sample_us
    cdef public object _penalty_per_second
    cdef public list _pending
    cdef public list _pnl_sample_times_us
    cdef public list _pnl_samples
    cdef public object _trade_logger
    cdef public list _trades
    cdef public object _user_order_seq
    cdef public object _user_traded_volume
    cdef public dict _visible_cache
    cdef public OrderBook book
    cdef public object config
    cdef public object current_ts_us
    cdef public object strategy
    cpdef submit_order(self, request)
    cpdef cancel_order(self, order_id)
    cpdef modify_order(self, order_id, new_quantity)
    cpdef _process_market_event(self, MarketEvent event)
    cpdef _activate_order(self, item)
    cpdef _activate_cancel(self, item)
    cpdef _rest(self, LiveOrder order)
    cpdef _remove(self, order_id)
    cpdef _activate_modify(self, item)
    cpdef _execute_taker(self, LiveOrder taker)
    cpdef _notify_fill(self, LiveOrder order, quantity, price)
    cpdef _visible_orders(self, side)
    cpdef _emit_public_snapshot(self)
    cpdef _exceeds_position_limit(self, side, quantity)
    cpdef _advance_time(self, timestamp_us)
    cpdef _accrue_breach_penalty(self, timestamp_us)
    cpdef _mark_to_market_pnl(self)
    cpdef _pnl_standard_error(self)
    cpdef _abs_inventory_quantile(self, quantile)
    cpdef _mark_out_value(self)
    cpdef _mark_price(self)

    cdef _core_run(self, backtest_csv)
    cdef _core_submit_order(self, request)
    cdef _core_cancel_order(self, order_id)
    cdef _core_modify_order(self, order_id, new_quantity)
    cdef _core_process_market_event(self, MarketEvent event)
    cdef _core_activate_order(self, item)
    cdef _core_activate_cancel(self, item)
    cdef _core_rest(self, LiveOrder order)
    cdef _core_remove(self, order_id)
    cdef _core_activate_modify(self, item)
    cdef _core_execute_taker(self, LiveOrder taker)
    cdef _core_notify_fill(self, LiveOrder order, quantity, price)
    cdef _core_visible_orders(self, side)
    cdef _core_emit_public_snapshot(self)
    cdef _core_exceeds_position_limit(self, side, quantity)
    cdef _core_advance_time(self, timestamp_us)
    cdef _core_accrue_breach_penalty(self, timestamp_us)
    cdef _core_mark_to_market_pnl(self)
    cdef _core_pnl_standard_error(self)
    cdef _core_abs_inventory_quantile(self, quantile)
    cdef _core_mark_out_value(self)
    cdef _core_mark_price(self)
cpdef object _view_of(LiveOrder order)
cdef LiveOrder _top_market_order(OrderBook book, side, depth)
cdef LiveOrder _cached_top_market_order(OrderBook book, side, depth, LiveOrder cached)
cdef LiveOrder _best_opposite_order(OrderBook book, side, bint allow_user_orders)
cdef bint _parse_arena_line(line, MarketEvent event) except -1
cdef LiveOrder _market_order_from_event(MarketEvent event)
cdef bint _can_drop_trade(ExchangeSimulator engine, LiveOrder taker, LiveOrder maker)
