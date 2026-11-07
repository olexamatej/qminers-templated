"""Paired S11/S09 train-only analysis of an already causal D02 grid artifact."""

from typing import Sequence

import numpy as np

from ofi import GridPoint

DATASET = "362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940"
TRAIN_START = 8_661
TRAIN_END = 7_200_000_000
GRID_US = 100_000
HORIZONS_US = (100_000, 1_000_000, 5_000_000)
BLOCKS = ((TRAIN_START, 2_400_000_000),
          (2_400_000_000, 4_800_000_000),
          (4_800_000_000, TRAIN_END))
BOOTSTRAP_US = 60_000_000
SEED = 20261107
REPLICATES = 2000
EMPTY_SENTINEL = "empty_sentinel"
D02_POLICY = "d02_consecutive_two_sided"


def _stats(x, y, signed_target):
    return np.array([len(x), x.sum(), y.sum(), (x*x).sum(), (y*y).sum(),
                     (x*y).sum(), signed_target.sum()], dtype=float)


def _metrics(s):
    n, sx, sy, sxx, syy, sxy, signed = s
    if n == 0:
        return {"count": 0, "mean_signed_target": None, "correlation": None}
    vx, vy = sxx-sx*sx/n, syy-sy*sy/n
    correlation = float(np.clip((sxy-sx*sy/n)/np.sqrt(vx*vy), -1, 1)) if vx > 0 and vy > 0 else None
    return {"count": int(n), "mean_signed_target": float(signed/n),
            "correlation": correlation}


def _interval(values):
    finite = [v for v in values if v is not None and np.isfinite(v)]
    return {"low": float(np.quantile(finite, .025)) if finite else None,
            "high": float(np.quantile(finite, .975)) if finite else None,
            "valid_replicates": len(finite)}


def paired_summary(ofi, imbalance, target, times, block_start, *, replicates=REPLICATES):
    """Resample forty fixed, nonoverlapping 60s time clusters, jointly by signal."""
    if replicates < 1:
        raise ValueError("bootstrap replicates must be positive")
    clusters = ((times-block_start)//BOOTSTRAP_US).astype(int)
    sufficient = np.zeros((2, 40, 7))
    for i, feature in enumerate((ofi, imbalance)):
        anchor_x = feature[0] if len(feature) else 0
        anchor_y = target[0] if len(target) else 0
        for cluster in range(40):
            mask = clusters == cluster
            sufficient[i, cluster] = _stats(feature[mask]-anchor_x, target[mask]-anchor_y,
                                           np.sign(feature[mask])*target[mask])
    # Restarting the seed makes draws identical for every horizon/block and signal.
    draws = np.random.default_rng(SEED).integers(0, 40, (replicates, 40))
    sampled = sufficient[:, draws, :].sum(axis=2)
    summaries = []
    boot_metrics = []
    for i, feature in enumerate((ofi, imbalance)):
        point = _metrics(sufficient[i].sum(axis=0))
        boot = [_metrics(s) for s in sampled[i]]
        point["positive_count"] = int((feature > 0).sum())
        point["negative_count"] = int((feature < 0).sum())
        point["zero_count"] = int((feature == 0).sum())
        point["ci95"] = {key: _interval([b[key] for b in boot])
                         for key in ("mean_signed_target", "correlation")}
        summaries.append(point)
        boot_metrics.append(boot)
    difference = {}
    for key in ("mean_signed_target", "correlation"):
        a, b = summaries[0][key], summaries[1][key]
        values = [(a[key]-b[key]) if a[key] is not None and b[key] is not None else None
                  for a, b in zip(*boot_metrics)]
        difference[key] = {"estimate": a-b if a is not None and b is not None else None,
                           "ci95": _interval(values)}
    return {"event_ofi": summaries[0], "touch_imbalance": summaries[1],
            "paired_difference": difference,
            "zero_predictor_mean_signed_target": 0.0 if len(target) else None,
            "zero_predictor_correlation": None,
            "occupied_time_clusters": int(len(np.unique(clusters)))}


def evaluate(points: Sequence[GridPoint], *, replicates=REPLICATES,
             ofi_policy=EMPTY_SENTINEL) -> dict:
    """Consume train grid only. No loading of tape, registry or economic suffix."""
    if not points:
        raise ValueError("D02 grid artifact is missing or empty")
    if ofi_policy not in (EMPTY_SENTINEL, D02_POLICY):
        raise ValueError("unknown OFI policy")
    if ofi_policy == EMPTY_SENTINEL and any(p.ofi_valid_transitions is not None for p in points):
        raise ValueError("D02 counters require explicit D02 OFI policy")
    times = np.array([p.grid_us for p in points], dtype=np.int64)
    if (np.any(times < TRAIN_START) or np.any(times >= TRAIN_END)
            or np.any(times % GRID_US) or np.any(np.diff(times) != GRID_US)):
        raise ValueError("expected contiguous epoch-aligned 100ms train-only grid")
    valid = []
    for p in points:
        if p.source_us is not None and not TRAIN_START <= p.source_us <= p.grid_us:
            raise ValueError("noncausal or out-of-train source timestamp")
        if (p.bid is None) != (p.bid_qty == 0) or (p.ask is None) != (p.ask_qty == 0):
            raise ValueError("price/quantity missingness mismatch")
        if p.bid_qty < 0 or p.ask_qty < 0:
            raise ValueError("negative touch quantity")
        valid.append(p.source_us is not None and p.bid is not None
                     and p.ask is not None and p.bid < p.ask)
    valid = np.asarray(valid)
    mid = np.array([(p.bid+p.ask)/2 if ok else np.nan for p, ok in zip(points, valid)])
    cumulative = np.array([p.event_ofi_cumulative for p in points], dtype=np.int64)
    flow = np.zeros(len(points), dtype=float)
    flow[1:] = np.diff(cumulative)
    qty = np.array([[p.bid_qty, p.ask_qty] for p in points], dtype=float)
    imbalance = np.divide(qty[:, 0]-qty[:, 1], qty.sum(axis=1),
                          out=np.zeros(len(points)), where=qty.sum(axis=1) > 0)
    available_window = np.array([False] + [p.source_us is not None for p in points[:-1]])
    if ofi_policy == D02_POLICY:
        for p in points:
            if (p.event_count is None or p.ofi_valid_transitions is None
                    or not 0 <= p.ofi_valid_transitions <= p.event_count):
                raise ValueError("D02 policy requires valid transition and event counters")
        events = np.array([p.event_count for p in points], dtype=np.int64)
        transitions = np.array([p.ofi_valid_transitions for p in points], dtype=np.int64)
        de, dv = np.diff(events), np.diff(transitions)
        if np.any(de < 0) or np.any(dv < 0) or np.any(dv > de):
            raise ValueError("inconsistent D02 cumulative counters")
        available_window[1:] &= de == dv
    rows = []
    for block_index, (start, end) in enumerate(BLOCKS):
        in_block = (times >= start) & (times < end)
        # A full backward feature window must fit inside this train block.
        feature_ok = available_window & (times-GRID_US >= start)
        for horizon in HORIZONS_US:
            offset = horizon//GRID_US
            future_indices = np.arange(len(points))+offset
            endpoint_exists = future_indices < len(points)
            safe_indices = np.minimum(future_indices, len(points)-1)
            not_purged = times+horizon < end
            usable = (in_block & feature_ok & valid & endpoint_exists
                      & not_purged & valid[safe_indices])
            index = np.flatnonzero(usable)
            target = mid[index+offset]-mid[index]
            summary = paired_summary(flow[index], imbalance[index], target,
                                     times[index], start, replicates=replicates)
            rows.append({"block": block_index+1, "start_us": start, "end_us": end,
                         "horizon_us": horizon, "grid_count": int(in_block.sum()),
                         "missing_current_bbo_count": int((in_block & ~valid).sum()),
                         "missing_feature_window_count": int((in_block & ~feature_ok).sum()),
                         "purged_count": int((in_block & ~not_purged).sum()),
                         "missing_label_count": int((in_block & not_purged &
                                                       (~endpoint_exists | ~valid[safe_indices])).sum()),
                         "paired_count": len(index), **summary})
    return {"schema": "s11-analysis-v2" if ofi_policy == D02_POLICY else "s11-analysis-v1",
            "ofi_policy": ofi_policy, "dataset": DATASET, "split": "train",
            "measurement_kind": "analytical_not_pnl", "grid_us": GRID_US,
            "feature_window_us": GRID_US, "bootstrap": {
                "cluster_us": BOOTSTRAP_US, "replicates": replicates,
                "seed": SEED, "interval": "percentile_95", "paired": True},
            "input_grid_count": len(points), "rows": rows}
