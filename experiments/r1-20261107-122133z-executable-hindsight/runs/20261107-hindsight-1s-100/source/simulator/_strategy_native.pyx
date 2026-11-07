# cython: language_level=3, boundscheck=False, wraparound=False
"""Local acceleration for the standalone regression strategies.

Use NumPy's own power kernel and dot implementation: libc pow and a reordered
sum can round differently enough to change an order at a decision threshold.
"""
import numpy as np
cimport numpy as cnp
from libc.math cimport exp, fabs, isfinite
from libc.string cimport memcmp, memcpy
from cpython.float cimport PyFloat_CheckExact
from cpython.long cimport PyLong_CheckExact
from libcpp.deque cimport deque
from libcpp.utility cimport pair
from collections import deque as python_deque
from simulator._models_native cimport LiveOrder

cnp.import_array()
cnp.import_ufunc()
ctypedef long long TimeInt
ctypedef void (*DotFunction)(void *, cnp.npy_intp, void *, cnp.npy_intp,
                            void *, cnp.npy_intp, void *)

cdef extern from 'numpy/arrayobject.h':
    ctypedef struct PyArray_ArrFuncs:
        DotFunction dotfunc
    PyArray_ArrFuncs *PyDataType_GetArrFuncs(cnp.PyArray_Descr *)


cdef class Predictor:
    cdef object powers, coefficients
    cdef cnp.ndarray monomials, output
    cdef double base[30]
    cdef double powered[30]
    cdef double exponents[30]
    cdef int indexes[1260]
    cdef cnp.int64_t cached_powers[1260]
    cdef int cached_count, cached_degree
    cdef int terms
    cdef DotFunction dot
    cdef cnp.PyUFuncGenericFunction power_loop
    cdef void *power_data

    def __init__(self, powers, coefficients):
        self.powers = powers
        self.coefficients = coefficients
        self.terms = -1
        self.cached_count = -1
        self.output = np.empty(())
        self.dot = PyDataType_GetArrFuncs(cnp.PyArray_DESCR(self.output)).dotfunc
        cdef int i, j
        for i in range(6):
            for j in range(5):
                self.exponents[5*i+j] = i
        cdef cnp.ufunc fn = np.power
        cdef cnp.PyUFuncObject_fields *data = cnp._PyUFuncObject_GET_ITEM_DATA(fn)
        self.power_loop = NULL
        for i in range(data.ntypes):
            if (data.types[3*i] == cnp.NPY_DOUBLE
                    and data.types[3*i+1] == cnp.NPY_DOUBLE
                    and data.types[3*i+2] == cnp.NPY_DOUBLE):
                self.power_loop = data.functions[i]
                self.power_data = data.data[i]
                break

    cpdef object predict(self, object features, object powers=None, object coefficients=None):
        """Observe model replacements and in-place edits on every prediction."""
        if powers is not None:
            self.powers = powers
        if coefficients is not None:
            self.coefficients = coefficients
        powers, coefficients = self.powers, self.coefficients
        cdef cnp.ndarray p, c, f
        cdef int i, j, degree=0, exponent, count, error_flags
        cdef double feature[5]
        cdef double coefficient, product, prediction
        cdef bint has_float=False
        if (self.power_loop == NULL or not cnp.PyArray_CheckExact(powers)
                or not cnp.PyArray_CheckExact(coefficients)):
            return self._fallback(features)
        p, c = powers, coefficients
        if (p.ndim != 2 or c.ndim != 1 or p.shape[1] != 5
                or p.shape[0] != c.shape[0] or not 0 < p.shape[0] <= 252
                or cnp.PyArray_TYPE(p) != cnp.NPY_INT64 or cnp.PyArray_TYPE(c) != cnp.NPY_DOUBLE
                or not cnp.PyArray_ISNOTSWAPPED(p) or not cnp.PyArray_ISNOTSWAPPED(c)
                or not cnp.PyArray_ISALIGNED(p) or not cnp.PyArray_ISALIGNED(c)):
            return self._fallback(features)
        if isinstance(features, cnp.ndarray):
            if not cnp.PyArray_CheckExact(features):
                return self._fallback(features)
            f = features
            if (f.ndim != 1 or f.shape[0] != 5 or cnp.PyArray_TYPE(f) != cnp.NPY_DOUBLE
                    or not cnp.PyArray_ISNOTSWAPPED(f)):
                return self._fallback(features)
            has_float = True
        elif (type(features) is not list and type(features) is not tuple) or len(features) != 5:
            return self._fallback(features)
        else:
            for value in features:
                if PyFloat_CheckExact(value) or type(value) is np.float64:
                    has_float = True
                elif not PyLong_CheckExact(value):
                    return self._fallback(features)
        if not has_float:
            return self._fallback(features)
        for j in range(5):
            try:
                feature[j] = features[j]
            except OverflowError:
                return self._fallback(features)
            if not isfinite(feature[j]) or fabs(feature[j]) > 3.:
                return self._fallback(features)
        count = p.shape[0]
        cdef char *p_data = <char *>cnp.PyArray_DATA(p)
        cdef char *c_data = <char *>cnp.PyArray_DATA(c)
        cdef cnp.npy_intp *p_stride = cnp.PyArray_STRIDES(p)
        cdef cnp.npy_intp *c_stride = cnp.PyArray_STRIDES(c)
        cdef cnp.int64_t power
        # Read live strided arrays; fitting code replaces and mutates these.
        for i in range(count):
            coefficient = (<double *>(c_data+i*c_stride[0]))[0]
            if not isfinite(coefficient) or fabs(coefficient) > 1e100:
                return self._fallback(features)
        cdef bint contiguous_powers = p_stride[1] == sizeof(cnp.int64_t) and p_stride[0] == 5*sizeof(cnp.int64_t)
        if (contiguous_powers and self.cached_count == count
                and memcmp(p_data, self.cached_powers, count*5*sizeof(cnp.int64_t)) == 0):
            degree = self.cached_degree
        else:
            self.cached_count = -1
            for i in range(count):
                for j in range(5):
                    power = (<cnp.int64_t *>(p_data+i*p_stride[0]+j*p_stride[1]))[0]
                    if power < 0 or power > 5:
                        return self._fallback(features)
                    exponent = <int>power
                    if exponent > degree:
                        degree = exponent
                    self.indexes[5*i+j] = 5*exponent+j
            if contiguous_powers:
                memcpy(self.cached_powers, p_data, count*5*sizeof(cnp.int64_t))
                self.cached_count, self.cached_degree = count, degree
        if self.terms != count:
            self.monomials = np.empty(count)
            self.terms = count
        # Zeroth/first powers are exact identities; higher powers retain NumPy's rounding.
        for j in range(5):
            self.powered[j] = 1.
            self.powered[5+j] = feature[j]
        for i in range(2, degree+1):
            for j in range(5):
                self.base[5*i+j] = feature[j]
        cdef cnp.npy_intp dims[1]
        cdef cnp.npy_intp strides[3]
        cdef char *args[3]
        dims[0] = (degree-1)*5
        strides[0] = strides[1] = strides[2] = sizeof(double)
        args[0] = <char *>(self.base+10)
        args[1] = <char *>(self.exponents+10)
        args[2] = <char *>(self.powered+10)
        cnp.PyUFunc_clearfperr()
        if degree > 1:
            self.power_loop(args, dims, strides, self.power_data)
        error_flags = cnp.PyUFunc_getfperr()
        cdef double *mono = <double *>cnp.PyArray_DATA(self.monomials)
        for i in range(count):
            product = 1.
            for j in range(5):
                product *= self.powered[self.indexes[5*i+j]]
            mono[i] = product
        error_flags |= cnp.PyUFunc_getfperr()
        self.dot(mono, sizeof(double), c_data, c_stride[0], &prediction, count, NULL)
        # Let NumPy reproduce its configured warnings/errors for exceptional data.
        if error_flags or cnp.PyUFunc_getfperr():
            return self._fallback(features)
        return prediction

    cdef object _fallback(self, object features):
        return float(np.prod(np.power(features, self.powers), axis=1) @ self.coefficients)


cdef class FeatureState:
    cdef deque[pair[TimeInt,double]] history0, history1, history2
    cdef object slow_history, flow_time, bid, ask
    cdef int flow_side

    def __init__(self):
        self.slow_history = None
        self.flow_time = None
        self.flow_side = 0

    cdef void _promote(self):
        """Retain all history when unusual timestamps need Python arithmetic."""
        self.slow_history = [
            python_deque((item.first, item.second) for item in self.history0),
            python_deque((item.first, item.second) for item in self.history1),
            python_deque((item.first, item.second) for item in self.history2),
        ]
        self.history0.clear()
        self.history1.clear()
        self.history2.clear()

    cdef object _python_prices(self, object timestamp, object bid_price, object ask_price):
        mid = (bid_price + ask_price) / 2
        features = []
        for history, lag, scale in zip(self.slow_history, (500_000, 2_000_000, 8_000_000), (5, 10, 15)):
            history.append((timestamp, mid))
            while len(history) > 1 and history[1][0] <= timestamp - lag:
                history.popleft()
            features.append(max(-3, min(3, (mid - history[0][1]) / scale)))
        elapsed = 0 if self.flow_time is None else (timestamp - self.flow_time) / 1_000_000
        # Python's math.exp raises on overflow; libc exp returns infinity.
        from math import exp as python_exp
        features.extend(self.flow_side * python_exp(-elapsed / decay) for decay in (1, 5))
        return features

    cdef void _update_flow(self, object timestamp, object trades):
        cdef object trade, flow=0
        for trade in trades:
            if trade.taker_owner == 'market':
                flow += trade.quantity if trade.book_side == 'ask' else -trade.quantity
        if flow:
            self.flow_time = timestamp
            self.flow_side = 1 if flow > 0 else -1

    cdef object _from_prices(self, object timestamp, object bid_price, object ask_price):
        cdef TimeInt ts
        cdef double mid, elapsed, change0, change1, change2
        if self.slow_history is not None:
            return self._python_prices(timestamp, bid_price, ask_price)
        if type(timestamp) is not int or type(bid_price) is not int or type(ask_price) is not int:
            self._promote()
            return self._python_prices(timestamp, bid_price, ask_price)
        try:
            ts = timestamp
        except OverflowError:
            self._promote()
            return self._python_prices(timestamp, bid_price, ask_price)
        if ts < -9223372036846775808:
            self._promote()
            return self._python_prices(timestamp, bid_price, ask_price)
        mid = (bid_price + ask_price) / 2
        self.history0.push_back(pair[TimeInt,double](ts, mid))
        self.history1.push_back(pair[TimeInt,double](ts, mid))
        self.history2.push_back(pair[TimeInt,double](ts, mid))
        while self.history0.size() > 1 and self.history0[1].first <= ts-500000:
            self.history0.pop_front()
        while self.history1.size() > 1 and self.history1[1].first <= ts-2000000:
            self.history1.pop_front()
        while self.history2.size() > 1 and self.history2[1].first <= ts-8000000:
            self.history2.pop_front()
        change0 = max(-3., min(3., (mid-self.history0.front().second)/5.))
        change1 = max(-3., min(3., (mid-self.history1.front().second)/10.))
        change2 = max(-3., min(3., (mid-self.history2.front().second)/15.))
        elapsed = 0 if self.flow_time is None else (timestamp-self.flow_time)/1_000_000
        if elapsed < 0:
            # Decreasing timestamps are accepted by direct strategy callers.
            from math import exp as python_exp
            return [change0, change1, change2,
                    self.flow_side*python_exp(-elapsed), self.flow_side*python_exp(-elapsed/5.)]
        return [change0, change1, change2, self.flow_side*exp(-elapsed), self.flow_side*exp(-elapsed/5.)]

    cpdef object features_top(self, object timestamp, object bid_price, object ask_price, object trades):
        self._update_flow(timestamp, trades)
        if bid_price is None or ask_price is None:
            return None
        return self._from_prices(timestamp, bid_price, ask_price)

    cpdef object features(self, object snapshot, object trades):
        cdef object order, bid=None, ask=None
        self._update_flow(snapshot.timestamp_us, trades)
        for order in snapshot.bids:
            if order.owner == 'market':
                bid = order
                break
        for order in snapshot.asks:
            if order.owner == 'market':
                ask = order
                break
        self.bid, self.ask = bid, ask
        if bid is None or ask is None:
            return None
        return self._from_prices(snapshot.timestamp_us, bid.price, ask.price)


cdef class RegressionCallbacks:
    """Known regression callback logic with live strategy state and module globals."""
    cdef object strategy
    cdef dict namespace
    cdef FeatureState state
    cdef Predictor predictor

    def __init__(self, strategy, namespace):
        self.strategy = strategy
        self.namespace = namespace
        self.state = FeatureState()
        self.predictor = Predictor(namespace['POWERS'], namespace['COEFFICIENTS'])

    @property
    def market_only(self):
        return True

    cpdef object features(self, object snapshot, object trades):
        return self.state.features(snapshot, trades)

    def on_order_book_change(self, snapshot, trades):
        cdef object features = self.state.features(snapshot, trades)
        self._trade(features, self.state.bid, self.state.ask, False)

    def on_top(self, timestamp, bid, ask, trades):
        cdef object bid_price, ask_price
        if bid is None:
            bid_price = None
        elif type(bid) is LiveOrder:
            bid_price = (<LiveOrder>bid).price
        else:
            bid_price = bid.price
        if ask is None:
            ask_price = None
        elif type(ask) is LiveOrder:
            ask_price = (<LiveOrder>ask).price
        else:
            ask_price = ask.price
        cdef object features = self.state.features_top(
            timestamp, bid_price, ask_price, trades)
        self._trade(features, bid, ask, True)

    cdef void _trade(self, object features, object bid, object ask, bint live):
        cdef object strategy = self.strategy
        cdef dict namespace = self.namespace
        cdef object side, quantity, best, order_id, available, price
        cdef int target
        cdef double prediction
        if features is None or strategy._orders:
            return
        prediction = self.predictor.predict(features, namespace['POWERS'], namespace['COEFFICIENTS'])
        if prediction > namespace['THRESHOLD']:
            target, side, best = 100, namespace['Side'].BUY, ask
        elif prediction < -namespace['THRESHOLD']:
            target, side, best = -100, namespace['Side'].SELL, bid
        else:
            return
        quantity = abs(target - strategy._inventory)
        if not quantity or best is None:
            return
        if live and type(best) is LiveOrder:
            available, price = (<LiveOrder>best).remaining_quantity, (<LiveOrder>best).price
        else:
            available, price = (best.remaining_quantity if live else best.quantity), best.price
        order_id = strategy.send_order(namespace['OrderRequest'](
            side=side, price=price, quantity=min(quantity, available),
            order_type=namespace['OrderType'].IOC))
        strategy._orders[order_id] = side

