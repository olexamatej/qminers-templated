"""Exact HB25 feature/OLS recipe extracted from the completed HB5 CV study.

Market replay ends at the last training cutoff. Each fit further contains every
feature/label information interval inside its own training prefix.
"""
from array import array
import hashlib
import numpy as np
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy
from .time_splits import LOOKBACK, LABEL_END

FEATURES = ('qi', 'qi3', 'qi_sp2', 'qi2', 'f100', 'f1s', 'f10s', 'dm1', 'dm10', 'dm60', 'half',
            'qid', 'ni', 'f300', 'f3s', 'v1s', 'tsl', 'lastdir', 'lastdir_tsl', 'qi_f1s', 'sp2',
            'lbq', 'laq', 'dm100', 'dm300')

def save(path, value):
    from .store import publish, json_bytes
    publish(path, json_bytes(value))

def config():
    return SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                            position_breach_penalty_per_second=10000., order_accept_delay_ms=5)

class Observer(BaseStrategy):
    """Parent observe.py's market-only L1/L2/flow recorder; packed rows bound RAM."""
    def __init__(self, all_trades=False):
        super().__init__()
        self.rows = array('q')
        self.all_trades = all_trades
        self.trades = array('q')

    def on_order_book_change(self, s, trades):
        if self.all_trades:
            for t in trades:
                if t.taker_owner == 'market':
                    self.trades.extend((t.timestamp_us,
                        t.quantity if t.book_side == 'ask' else -t.quantity, t.quantity))
        b = s.bids[0].price if s.bids else 0
        a = s.asks[0].price if s.asks else 0
        bq = aq = bq2 = aq2 = nb = na = 0
        for o in s.bids:
            if o.price == b:
                bq += o.quantity
                nb += 1
            elif o.price == b - 1:
                bq2 += o.quantity
            else:
                break
        for o in s.asks:
            if o.price == a:
                aq += o.quantity
                na += 1
            elif o.price == a + 1:
                aq2 += o.quantity
            else:
                break
        bv = sum(t.quantity for t in trades if t.book_side == 'ask')
        sv = sum(t.quantity for t in trades if t.book_side == 'bid')
        if b and a and a > b:
            self.rows.extend((s.timestamp_us, b, a, bq, aq, bq2, aq2, nb, na, bv, sv))

    def on_private_order_update(self, event):
        pass


def prepare(data, cache, end_us, *, all_trades=False):
    """Parent cv_fit.py / fit_v2.py features and demeaned 1.005 s target.

    Only the prefix before end_us is replayed. Every row's actual feature dependency start is
    tracked, including a stale last-mid-change anchor older than 60 seconds.
    """
    cache.mkdir(parents=True, exist_ok=True)
    obs = Observer(all_trades=all_trades)
    sim = ExchangeSimulator(obs, config())
    sim.run(data, start_us=0, end_us=end_us)
    d = np.frombuffer(obs.rows, dtype=np.int64).reshape(-1, 11)
    np.save(cache / 'market.npy', d)
    if all_trades:
        np.save(cache / 'flow.npy', np.frombuffer(obs.trades, dtype=np.int64).reshape(-1, 3))
    del sim, obs, d
    d = np.load(cache / 'market.npy', mmap_mode='r')
    ts = d[:, 0]
    mid = (d[:, 1] + d[:, 2]) * .5
    spread = d[:, 2] - d[:, 1]
    bq, aq, bq2, aq2 = (d[:, k] for k in (3, 4, 5, 6))
    qi = (bq - aq) / (bq + aq)
    cf = np.cumsum(d[:, 9] - d[:, 10])
    cv = np.cumsum(d[:, 9] + d[:, 10])
    def back(w):
        return np.maximum(np.searchsorted(ts, ts - w, side='right') - 1, 0)
    if all_trades:
        flow = np.load(cache / 'flow.npy', mmap_mode='r')
        flow_times = flow[:, 0]
        if np.any(np.diff(flow_times) < 0):
            raise ValueError('Trade timestamps must be chronological')
        cf = np.r_[0, np.cumsum(flow[:, 1])]
        cv = np.r_[0, np.cumsum(flow[:, 2])]
    def win(cs, w):
        if all_trades:
            return cs[np.searchsorted(flow_times, ts, side='right')] - cs[
                np.searchsorted(flow_times, ts - w, side='right')]
        return cs - cs[back(w)]
    change = np.r_[True, np.diff(mid) != 0]
    last = np.maximum.accumulate(np.where(change, np.arange(len(ts)), 0))
    tsl = np.log1p((ts - ts[last]) / 1000.)
    direction = np.sign(np.r_[0., np.diff(mid)])[last]
    f1 = np.tanh(win(cf, 1_000_000) / 1000.)
    x = np.lib.format.open_memmap(cache / 'features.npy', mode='w+', dtype='float64', shape=(len(ts), 26))
    x[:, 0] = 1
    # Exact parent feature order. Assign one at a time to bound memory.
    x[:, 1] = qi
    x[:, 2] = qi ** 3
    x[:, 3] = qi * (spread > 1)
    x[:, 4] = (bq2 - aq2) / (bq2 + aq2 + 1)
    x[:, 5] = np.tanh(win(cf, 100_000) / 300.)
    x[:, 6] = f1
    x[:, 7] = np.tanh(win(cf, 10_000_000) / 3000.)
    for col, lag in ((8, 1_000_000), (9, 10_000_000), (10, 60_000_000), (24, 100_000), (25, 300_000)):
        x[:, col] = mid - mid[back(lag)]
    x[:, 11] = (spread % 2 == 1) * np.sign(qi)
    x[:, 12] = (bq + bq2 - aq - aq2) / (bq + bq2 + aq + aq2)
    x[:, 13] = (d[:, 7] - d[:, 8]) / (d[:, 7] + d[:, 8])
    x[:, 14] = np.tanh(win(cf, 300_000) / 500.)
    x[:, 15] = np.tanh(win(cf, 3_000_000) / 2000.)
    x[:, 16] = np.log1p(win(cv, 1_000_000))
    x[:, 17] = tsl
    x[:, 18] = direction
    x[:, 19] = direction / (1 + tsl)
    x[:, 20] = qi * f1
    x[:, 21] = spread > 1
    x[:, 22] = np.log1p(bq)
    x[:, 23] = np.log1p(aq)
    x.flush()
    label_end = ts + LABEL_END
    y = mid[np.searchsorted(ts, label_end, side='right') - 1] - mid[np.searchsorted(ts, ts + 5000, side='right') - 1]
    # The 60 s lag uses the last mid change at/before its cutoff; its
    # timestamp can be older than the nominal lookback. Include lastdir/tsl.
    info_start = np.minimum(ts - LOOKBACK, ts[last[back(LOOKBACK)]])
    np.savez(cache / 'labels.npz', ts=ts, y=y, information_start=info_start,
             information_end=label_end, label_available=label_end <= ts[-1])
    save(cache / 'extraction.json', {'rows': len(ts), 'first_us': int(ts[0]), 'last_us': int(ts[-1]),
         'end_exclusive_us': end_us, 'feature_order': list(FEATURES),
         'flow_recipe': 'all-market-trades-execution-time' if all_trades else 'valid-book-callback-time',
         'flow_contract': 'all-trades-original-timestamps-v1' if all_trades else 'legacy-valid-callback-v1',
         'source': 'market-only parent observe.py + cv_fit.py, no holdout replay'})


def fit(fold, cache, directory):
    z = np.load(cache / 'labels.npz')
    mask = fold.training_mask(z['information_start'], z['information_end']) & z['label_available']

    if mask.sum() <= 26:
        raise ValueError('HB25 training prefix has fewer than 27 eligible observations')
    lo, hi = fold.validation

    if np.any(mask & (z['information_end'] >= lo) & (z['information_start'] < hi)):
        raise ValueError('Training information overlaps validation')
    x = np.load(cache / 'features.npy', mmap_mode='r')
    y = z['y'][mask]
    # Parent fit_v2 convention: demean training target, include intercept,
    # fit ordinary least squares with no scaling or hyperparameter search.
    beta, _, rank, singular = np.linalg.lstsq(x[mask], y - y.mean(), rcond=None)
    if rank != x.shape[1] or not np.all(np.isfinite(beta)):
        raise ValueError('HB25 fit is rank deficient or nonfinite')
    result = {'intercept': float(beta[0]), 'coef': beta[1:].tolist(), 'training_rows': int(mask.sum()),
              'target_mean_removed': float(y.mean()), 'rank': int(rank),
              'mask_sha256': hashlib.sha256(np.packbits(mask).tobytes()).hexdigest(),
              'first_training_us': int(z['ts'][mask][0]), 'last_training_us': int(z['ts'][mask][-1]),
              'fold': fold.to_dict(), 'lookback_us': LOOKBACK, 'label_end_us': LABEL_END,
              'information_intervals_contained': True}
    save(directory / 'fit.json', result)
    return result

