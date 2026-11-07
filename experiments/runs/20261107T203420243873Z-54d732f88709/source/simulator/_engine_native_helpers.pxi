# Appended to the generated engine; integer arithmetic keeps Python's range.
@cython.locals(level=_PriceLevel, order=LiveOrder)
def _top_market_order(book, side, depth):
    if side == _BUY:
        prices, levels = reversed(book._bid_prices), book._bids
    else:
        prices, levels = book._ask_prices, book._asks
    best_price = None
    for price in prices:
        level = levels[price]
        for order in level.queue:
            if order.remaining_quantity <= 0:
                continue
            if best_price is None:
                best_price = price
            if abs(price - best_price) >= depth:
                return None
            if order.owner == 'market':
                return order
    return None


@cython.locals(prices=list)
def _cached_top_market_order(book, side, depth, cached):
    if cached is not None and cached.owner == 'market' and cached.remaining_quantity > 0:
        prices = book._bid_prices if side == _BUY else book._ask_prices
        if (prices and cached.price == (prices[-1] if side == _BUY else prices[0])
                and book._orders.get(cached.order_id) is cached):
            return cached
    return _top_market_order(book, side, depth)


@cython.locals(level=_PriceLevel, order=LiveOrder, prices=list, levels=dict)
def _best_opposite_order(book, side, allow_user_orders):
    if (type(book) is not OrderBook
            or 'best_opposite_order' in book._native_instance_dict):
        return book.best_opposite_order(side, allow_user_orders=allow_user_orders)
    if side == _BUY:
        prices, levels = book._ask_prices, book._asks
    else:
        prices, levels = book._bid_prices, book._bids
    if not prices:
        return None
    level = levels[prices[0] if side == _BUY else prices[-1]]
    if level.queue:
        order = level.queue[0]
        if allow_user_orders or order.owner == 'market':
            assert order.side != side, 'Order side should match the queue it is in'
            assert order.remaining_quantity > 0, 'Order with no remaining quantity should not be in the book'
            return order
    for price in prices if side == _BUY else reversed(prices):
        level = levels[price]
        for order in level.queue:
            if allow_user_orders or order.owner == 'market':
                assert order.side != side, 'Order side should match the queue it is in'
                assert order.remaining_quantity > 0, 'Order with no remaining quantity should not be in the book'
                return order
    return None


@cython.locals(order=LiveOrder)
def _market_order_from_event(event):
    # Only the default validated iterator reaches this constructor.
    order = LiveOrder.__new__(LiveOrder)
    order.order_id = event.order_id
    order.owner = 'market'
    order.side = event.side
    order.price = event.price
    order.initial_quantity = event.volume
    order.remaining_quantity = event.volume
    order.order_type = event.order_type
    order.created_at_us = event.timestamp_us
    order.client_order_id = order.view = None
    return order


def _can_drop_trade(engine, taker, maker):
    # Stock Trend returns before reading trades while an IOC remains in flight.
    return (engine._native_on_top is not None and not engine._native_market_only
            and engine._native_on_top is engine._native_original_on_top
            and engine.strategy.on_order_book_change is engine._native_public_callback
            and not engine._native_instance_dict and not engine.book._native_instance_dict
            and type(engine._logger) is RunLogger and not engine._logger._native_instance_dict
            and engine._logger._file is None
            and not (engine._log_run or engine._log_events or engine._log_trades or engine._log_deltas)
            and taker.owner == 'market' and maker.owner == 'market'
            and engine.strategy._order_in_flight
            and engine.book._user_quantity[_BUY] == 0 and engine.book._user_quantity[_SELL] == 0)


from cython.cimports.cpython.unicode import PyUnicode_AsUTF8AndSize
from cython.cimports.cpython.conversion import PyOS_string_to_double
from cython.cimports.libc.string import memcpy, memcmp
from cython.cimports.libc.math import round as _c_round, fabs
from cython.cimports.cpython.long import PyLong_FromDouble

_CSV_READER = csv.reader


def _parse_arena_line(line, event):
    data = cython.declare(cython.p_const_char)
    size = cython.declare(cython.Py_ssize_t)
    limit = cython.declare(cython.Py_ssize_t)
    cuts = cython.declare(cython.Py_ssize_t[8])
    timestamp = cython.declare(cython.char[64])
    stop = cython.declare(cython.p_char)
    index = cython.declare(cython.Py_ssize_t)
    start = cython.declare(cython.Py_ssize_t)
    end = cython.declare(cython.Py_ssize_t)
    count = cython.declare(cython.int, 1)
    column = cython.declare(cython.int)
    character = cython.declare(cython.int)
    volume = cython.declare(cython.ulonglong, 0)
    price = cython.declare(cython.ulonglong, 0)
    value = cython.declare(cython.ulonglong)
    seconds = cython.declare(cython.double)
    rounded = cython.declare(cython.double)
    insert = cython.declare(cython.bint)
    data = PyUnicode_AsUTF8AndSize(line, cython.address(size))
    while size and (data[size - 1] == 10 or data[size - 1] == 13):
        size -= 1
    cuts[0] = 0
    for index in range(size):
        character = data[index]
        if character < 32 or character >= 127 or character == 34:
            return False
        if character == 44:
            if count == 7:
                return False
            cuts[count] = index + 1
            count += 1
    if count != 7 or cuts[1] < 2 or cuts[1] > 64:
        return False
    cuts[7] = size + 1
    limit = csv.field_size_limit()
    for column in range(7):
        if cuts[column + 1] - cuts[column] - 1 > limit:
            return False
    start, end = cuts[1], cuts[2] - 1
    if end - start != 6:
        return False
    if memcmp(data + start, b'Insert', 6) == 0:
        insert = True
    elif memcmp(data + start, b'Cancel', 6) == 0:
        insert = False
    else:
        return False
    # Common arena rows use decimal seconds; all other CSV grammar uses csv.reader.
    for index in range(cuts[1] - 1):
        character = data[index]
        if not (48 <= character <= 57 or character == 46):
            return False
    memcpy(timestamp, data, cuts[1] - 1)
    timestamp[cuts[1] - 1] = 0
    seconds = PyOS_string_to_double(timestamp, cython.address(stop), cython.NULL)
    if stop != timestamp + cuts[1] - 1:
        return False
    if insert:
        if cuts[4] - cuts[3] != 2 or data[cuts[3]] not in (65, 66):
            return False
        for column in (4, 5):
            start, end = cuts[column], cuts[column + 1] - 1
            if start == end:
                return False
            value = 0
            for index in range(start, end):
                character = data[index]
                if character < 48 or character > 57 or value > 100000000000000:
                    return False
                value = value * 10 + character - 48
            if not value:
                return False
            if column == 4:
                volume = value
            else:
                price = value
    seconds *= 1000000.0
    rounded = _c_round(seconds)
    if fabs(seconds - rounded) == 0.5:
        rounded = 2.0 * _c_round(seconds / 2.0)
    event.timestamp_us = PyLong_FromDouble(rounded)
    event.operation = MarketOperation.INSERT if insert else MarketOperation.CANCEL
    event.order_id = line[cuts[2]:cuts[3] - 1]
    if insert:
        event.side = _BUY if data[cuts[3]] == 66 else _SELL
        event.volume = volume
        event.price = price
        event.order_type = _IOC if size - cuts[6] == 1 and data[cuts[6]] == 70 else _LIMIT
    else:
        event.side = event.volume = event.price = event.order_type = None
    return True


@cython.locals(event=MarketEvent, overrides=dict)
def _native_iter_backtest(path, overrides):
    if csv.reader is not _CSV_READER:
        yield from ExchangeSimulator.iter_backtest(path)
        return
    lines = iter(_backtest_lines(path))
    reader = csv.reader(lines)
    header = next(reader, None)
    dialect = reader.dialect
    if (header != ['Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan']
            or dialect.delimiter != ',' or dialect.quotechar != '"'
            or dialect.escapechar is not None or not dialect.doublequote
            or dialect.skipinitialspace or dialect.quoting != csv.QUOTE_MINIMAL or dialect.strict):
        yield from ExchangeSimulator.iter_backtest(path)
        return
    event = MarketEvent(0, MarketOperation.CANCEL, '')
    for line in lines:
        if _parse_arena_line(line, event):
            if overrides:
                yield MarketEvent(event.timestamp_us, event.operation, event.order_id, event.side,
                                  event.volume, event.price, event.order_type)
            else:
                yield event
            continue
        for row in _CSV_READER(itertools.chain((line,), lines), dialect=dialect):
            timestamp_us = int(round(float(row[0]) * 1_000_000))
            operation = row[1]
            order_id = row[2]
            if operation == 'Insert':
                yield MarketEvent(timestamp_us, MarketOperation.INSERT, order_id,
                                  _SIDE_BY_VALUE.get(row[3]) or Side(row[3]),
                                  int(row[4]), int(row[5]), _IOC if row[6] == 'F' else _LIMIT)
            elif operation == 'Cancel':
                yield MarketEvent(timestamp_us, MarketOperation.CANCEL, order_id)
            else:
                raise ValueError(f'Unsupported operation: {operation}')
        return
