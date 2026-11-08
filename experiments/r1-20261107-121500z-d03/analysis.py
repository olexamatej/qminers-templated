"""Pure timing diagnostics for the Round 1 D03 experiment."""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil, floor
from numbers import Integral
from typing import Iterable


LATENCY_US = 5_000
INTENSITY_WINDOW_US = 1_000_000
QUANTILE_PROBABILITIES = (0.50, 0.90, 0.95, 0.99)


@dataclass(frozen=True)
class ActivationObservation:
    submitted_us: int
    actual_internal_activation_us: int
    public_callback_us: int | None = None


def _integer(value: object, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, Integral):
        raise TypeError(f"{name} must be an integer")
    return int(value)


def _ordered_times(event_times_us: Iterable[int]) -> tuple[int, ...]:
    times = tuple(_integer(value, "event timestamp") for value in event_times_us)
    if any(current < previous for previous, current in zip(times, times[1:])):
        raise ValueError("event timestamps must be nondecreasing in input order")
    return times


def _summary(values: Iterable[int]) -> dict[str, int | float | None]:
    ordered = sorted(_integer(value, "summary value") for value in values)
    if not ordered:
        return {
            "count": 0,
            "min": None,
            "p50": None,
            "p90": None,
            "p95": None,
            "p99": None,
            "max": None,
        }

    def quantile(probability: float) -> float:
        position = (len(ordered) - 1) * probability
        lower = floor(position)
        upper = ceil(position)
        return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)

    return {
        "count": len(ordered),
        "min": ordered[0],
        "p50": quantile(0.50),
        "p90": quantile(0.90),
        "p95": quantile(0.95),
        "p99": quantile(0.99),
        "max": ordered[-1],
    }


def interarrival_us(event_times_us: Iterable[int]) -> tuple[int, ...]:
    """Return adjacent timestamp differences without sorting or deduplicating."""
    times = _ordered_times(event_times_us)
    return tuple(current - previous for previous, current in zip(times, times[1:]))


def event_timing_diagnostics(event_times_us: Iterable[int]) -> dict[str, object]:
    """Summarize row-order gaps, one-second counts, short-gap bursts and long gaps."""
    times = _ordered_times(event_times_us)
    gaps = tuple(current - previous for previous, current in zip(times, times[1:]))

    bins: list[dict[str, int | float]] = []
    if times:
        anchor_us = times[0]
        counts = [0] * ((times[-1] - anchor_us) // INTENSITY_WINDOW_US + 1)
        for timestamp_us in times:
            bin_index = (timestamp_us - anchor_us) // INTENSITY_WINDOW_US
            counts[bin_index] += 1
        bins = [
            {
                "start_us": anchor_us + index * INTENSITY_WINDOW_US,
                "end_us": anchor_us + (index + 1) * INTENSITY_WINDOW_US,
                "event_count": count,
                "events_per_second": float(count),
            }
            for index, count in enumerate(counts)
        ]

    burst_sizes: list[int] = []
    burst_durations_us: list[int] = []
    burst_start_index: int | None = None
    burst_end_index: int | None = None
    for gap_index, gap_us in enumerate(gaps):
        if gap_us < LATENCY_US:
            if burst_start_index is None:
                burst_start_index = gap_index
            burst_end_index = gap_index + 1
        elif burst_start_index is not None and burst_end_index is not None:
            burst_sizes.append(burst_end_index - burst_start_index + 1)
            burst_durations_us.append(times[burst_end_index] - times[burst_start_index])
            burst_start_index = None
            burst_end_index = None
    if burst_start_index is not None and burst_end_index is not None:
        burst_sizes.append(burst_end_index - burst_start_index + 1)
        burst_durations_us.append(times[burst_end_index] - times[burst_start_index])

    burst_event_count = sum(burst_sizes)
    long_gaps = tuple(gap for gap in gaps if gap >= LATENCY_US)
    return {
        "event_count": len(times),
        "interarrival_us": _summary(gaps),
        "intensity_1s": {
            "window_us": INTENSITY_WINDOW_US,
            "anchor_us": times[0] if times else None,
            "event_count": len(times),
            "max_events_per_second": max((row["event_count"] for row in bins), default=0),
            "bins": bins,
        },
        "sub_latency_bursts": {
            "threshold_us": LATENCY_US,
            "definition": "maximal event runs joined by consecutive interarrival gaps < threshold_us; singleton events excluded",
            "count": len(burst_sizes),
            "event_count": burst_event_count,
            "event_share": burst_event_count / len(times) if times else 0.0,
            "events_per_burst": _summary(burst_sizes),
            "duration_us": _summary(burst_durations_us),
        },
        "long_gaps": {
            "threshold_us": LATENCY_US,
            "comparison": ">=",
            "interarrival_us": _summary(long_gaps),
        },
    }


def hypothetical_callback_delay_summary(
    event_times_us: Iterable[int], *, latency_us: int = LATENCY_US
) -> dict[str, object]:
    """Measure callback wait after hypothetical submissions at every event row.

    For each row timestamp, this assumes a hypothetical submission at that time,
    then finds the first market row at or after its ready timestamp. The public
    callback follows that row. This is a market-schedule diagnostic, not an
    observation of real user-order activation or callback logs.
    """
    times = _ordered_times(event_times_us)
    latency = _integer(latency_us, "latency_us")
    if latency <= 0:
        raise ValueError("latency_us must be positive")

    delays: list[int] = []
    next_callback_index = 0
    right_censored_count = 0
    for submitted_us in times:
        ready_us = submitted_us + latency
        while (
            next_callback_index < len(times)
            and times[next_callback_index] < ready_us
        ):
            next_callback_index += 1
        if next_callback_index == len(times):
            right_censored_count += 1
        else:
            delays.append(times[next_callback_index] - ready_us)

    return {
        "latency_us": latency,
        "submission_basis": "one hypothetical submission at every market-event row timestamp",
        "submission_count": len(times),
        "callback_observed_within_interval_count": len(delays),
        "right_censored_at_interval_end_count": right_censored_count,
        "delay_after_ready_us": _summary(delays),
    }


def required_ready_us(submitted_us: int, latency_us: int = LATENCY_US) -> int:
    submitted = _integer(submitted_us, "submitted_us")
    latency = _integer(latency_us, "latency_us")
    if latency <= 0:
        raise ValueError("latency_us must be positive")
    return submitted + latency


def is_ready_by_market_event(required_ready_us: int, market_event_us: int) -> bool:
    """The simulator activates due actions before a row when ready_at_us <= row time."""
    ready = _integer(required_ready_us, "required_ready_us")
    event = _integer(market_event_us, "market_event_us")
    return ready <= event


def activation_timing_row(
    submitted_us: int,
    actual_internal_activation_us: int,
    public_callback_us: int | None = None,
    *,
    latency_us: int = LATENCY_US,
) -> dict[str, int | None]:
    submitted = _integer(submitted_us, "submitted_us")
    activated = _integer(actual_internal_activation_us, "actual_internal_activation_us")
    callback = (
        None
        if public_callback_us is None
        else _integer(public_callback_us, "public_callback_us")
    )
    ready = required_ready_us(submitted, latency_us)
    return {
        "submitted_us": submitted,
        "required_ready_us": ready,
        "actual_internal_activation_us": activated,
        "internal_activation_delta_us": activated - ready,
        "public_callback_us": callback,
        "public_callback_delay_after_ready_us": None if callback is None else callback - ready,
        "public_callback_delay_after_activation_us": None if callback is None else callback - activated,
    }


def activation_timing_summary(
    observations: Iterable[ActivationObservation], *, latency_us: int = LATENCY_US
) -> dict[str, object]:
    """Separate internal activation lag from the later public callback delay."""
    latency = _integer(latency_us, "latency_us")
    if latency <= 0:
        raise ValueError("latency_us must be positive")

    internal_deltas: list[int] = []
    callback_after_ready: list[int] = []
    callback_after_activation: list[int] = []
    early_count = on_time_count = late_count = 0
    observation_count = callback_count = 0

    for observation in observations:
        row = activation_timing_row(
            observation.submitted_us,
            observation.actual_internal_activation_us,
            observation.public_callback_us,
            latency_us=latency,
        )
        delta = row["internal_activation_delta_us"]
        assert delta is not None
        internal_deltas.append(delta)
        observation_count += 1
        if delta < 0:
            early_count += 1
        elif delta == 0:
            on_time_count += 1
        else:
            late_count += 1

        if observation.public_callback_us is not None:
            ready_delay = row["public_callback_delay_after_ready_us"]
            activation_delay = row["public_callback_delay_after_activation_us"]
            assert ready_delay is not None and activation_delay is not None
            callback_after_ready.append(ready_delay)
            callback_after_activation.append(activation_delay)
            callback_count += 1

    return {
        "latency_us": latency,
        "observation_count": observation_count,
        "internal_activation": {
            "early_count": early_count,
            "on_time_count": on_time_count,
            "late_count": late_count,
            "delta_us": _summary(internal_deltas),
        },
        "public_callback": {
            "observed_count": callback_count,
            "delay_after_ready_us": _summary(callback_after_ready),
            "delay_after_activation_us": _summary(callback_after_activation),
        },
    }
