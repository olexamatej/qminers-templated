cdef class LiveOrder:
    cdef public object order_id
    cdef public object owner
    cdef public object side
    cdef public object price
    cdef public object initial_quantity
    cdef public object remaining_quantity
    cdef public object order_type
    cdef public object created_at_us
    cdef public object client_order_id
    cdef public object view

cdef class MarketEvent:
    cdef public object timestamp_us
    cdef public object operation
    cdef public object order_id
    cdef public object side
    cdef public object volume
    cdef public object price
    cdef public object order_type

cdef class OrderBookSnapshot:
    cdef public object timestamp_us
    cdef public object bids
    cdef public object asks
