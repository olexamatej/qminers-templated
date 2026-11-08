"""Deeper Round 4 checks: joint distributions, native states, and uncertainty.

Run: uv run python round4_joint_statistics.py > /tmp/round4-joint-statistics.json
Reads only the original tape; no synthetic market tape or data partitions are written.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize, special, stats
from scipy.optimize import minimize
from scipy.special import ndtr
from scipy.ndimage import uniform_filter1d, binary_closing, binary_opening

from round4_forensics import find_chains
from round4_statistics import quiet_windows
from simulator.models import MarketOperation, Side
from simulator.simulator import ExchangeSimulator
from simulator.strategy import BaseStrategy



class ExtendedProbe(ExchangeSimulator):
    def __init__(self, volumes, id_offset, event_count, observer=None):
        super().__init__(BaseStrategy())
        self.volumes = volumes
        self.id_offset = id_offset
        self.insert_features = []
        self.cancel_features = []
        self.samples = []
        self.next_sample = 50_000
        self.first_fill = np.full(len(volumes), np.nan)
        self.full_fill = np.full(len(volumes), np.nan)
        self.last_fill = np.full(len(volumes), np.nan)
        self.filled = np.zeros(len(volumes), dtype=np.int64)
        self.event_states = np.empty((event_count, 3))
        self.event_index = 0
        self.observer = observer

    def quotes(self):
        bid = self.book.best_opposite_order(Side.SELL)
        ask = self.book.best_opposite_order(Side.BUY)
        return bid.price if bid else np.nan, ask.price if ask else np.nan

    def level(self, side, price):
        levels = self.book._bids if side == Side.BUY else self.book._asks
        level = levels.get(price)
        return [order.remaining_quantity for order in level.queue if order.remaining_quantity] if level else []

    def _process_market_event(self, event):
        if self.observer is not None:
            self.observer.observe(self.book, event)
        bid, ask = self.quotes()
        while self.next_sample < event.timestamp_us:
            bid_q = sum(self.level(Side.BUY, bid))
            ask_q = sum(self.level(Side.SELL, ask))
            bd = sum(sum(self.level(Side.BUY, bid-k)) for k in range(8))
            ad = sum(sum(self.level(Side.SELL, ask+k)) for k in range(8))
            self.samples.append((self.next_sample/1e6, bid, ask, bid_q, ask_q, bd, ad))
            self.next_sample += 50_000
        j = int(event.order_id) - self.id_offset
        if event.operation == MarketOperation.INSERT:
            quantities = self.level(event.side, event.price)
            self.insert_features.append((bid, ask, sum(self.level(Side.BUY, bid)),
                                         sum(self.level(Side.SELL, ask)), sum(quantities), len(quantities)))
        else:
            order = self.book.get(event.order_id)
            self.cancel_features.append((j, event.timestamp_us/1e6, bid, ask,
                                         order.remaining_quantity if order else 0))
        super()._process_market_event(event)
        post_bid, post_ask = self.quotes()
        self.event_states[self.event_index] = (event.timestamp_us/1e6, post_bid, post_ask)
        self.event_index += 1
        for trade in self._trades:
            for order_id in (trade.maker_order_id, trade.taker_order_id):
                k = int(order_id) - self.id_offset
                self.filled[k] += trade.quantity
                if np.isnan(self.first_fill[k]):
                    self.first_fill[k] = event.timestamp_us/1e6
                self.last_fill[k] = event.timestamp_us/1e6
                if self.filled[k] == self.volumes[k]:
                    self.full_fill[k] = event.timestamp_us/1e6


def fit_log_hist(q, counts, selected=False, start=None):
    upper = np.log(q+.5)
    lower = np.where(q==1, -np.inf, np.log(q-.5))
    def loss(theta):
        mu, logsigma = theta
        sigma = np.exp(logsigma)
        a, b = (lower-mu)/sigma, (upper-mu)/sigma
        mass = np.where(b<0, ndtr(b)-ndtr(a), ndtr(-a)-ndtr(-b))
        normalizer = ndtr((np.log(20.5)-mu)/sigma)+ndtr((mu-np.log(599.5))/sigma) if selected else 1
        return -float(counts @ np.log(np.maximum(mass,1e-300)/normalizer))/counts.sum()
    start = start if start is not None else [np.log(14.28 if selected else 60), np.log(1.8 if selected else 1.4)]
    fit = minimize(loss,start,method='Nelder-Mead',options={'xatol':1e-7,'fatol':1e-10})
    if not fit.success:
        raise RuntimeError(fit.message)
    return fit.x, loss


def mark_validation(x, replicates=128):
    rng=np.random.default_rng(67423)
    result={}
    for name,mask,selected in [
        ('ordinary_ioc',x.Lifespan.eq('F')&~x.meta,False),
        ('passive_tails',x.Lifespan.eq('G')&(x.Volume.le(20)|x.Volume.ge(600)),True)]:
        frame=x.loc[mask]
        q,index=np.unique(frame.Volume.to_numpy(),return_inverse=True)
        block=(frame.Time.to_numpy()//100).astype(int)
        hist=np.bincount(block*len(q)+index,minlength=60*len(q)).reshape(60,len(q))
        counts=hist.sum(axis=0)
        theta,loss=fit_log_hist(q,counts,selected)
        bootstrap=[]
        for _ in range(replicates):
            weights=rng.multinomial(60,np.full(60,1/60))
            fitted,_=fit_log_hist(q,weights@hist,selected,theta)
            bootstrap.append(np.exp(fitted))
        first,_=fit_log_hist(q,hist[:30].sum(axis=0),selected,theta)
        second,second_loss=fit_log_hist(q,hist[30:].sum(axis=0),selected,theta)
        tails=[]
        for quantile in [.95,.99,.999]:
            observed=float(frame.Volume.quantile(quantile))
            tails.append({'probability':quantile,'empirical_quantile':observed})
        result[name]={
            'n':len(frame),'fit_median_sigma':np.exp(theta).tolist(),
            'block_bootstrap_95pct':np.quantile(bootstrap,[.025,.975],axis=0).tolist(),
            'block_seconds':100,'replicates':replicates,
            'first_half_fit_median_sigma':np.exp(first).tolist(),
            'second_half_fit_median_sigma':np.exp(second).tolist(),
            'second_half_nll_first_half_fit':second_loss(first),
            'second_half_nll_second_half_fit':second_loss(second),
            'selected_sample_tail_quantiles':tails}
    return result


def liquidity_checks(x, tape, replay, mark_fit):
    quantities=x.Volume.to_numpy()
    limit=x.Lifespan.eq('G').to_numpy()
    features=replay['inserts']
    filled=replay['filled']
    assert np.all(filled<=quantities)
    assert int(filled[limit].sum())==int(filled[~limit].sum())
    result={'matching_accounting':{},'immediate_quantity15':{}}
    for label,mask in [('limits',limit),('ioc',~limit)]:
        count=int(mask.sum())
        result['matching_accounting'][label]={
            'orders':count,'zero_fill_fraction':float((filled[mask]==0).mean()),
            'partial_fill_fraction':float(((filled[mask]>0)&(filled[mask]<quantities[mask])).mean()),
            'full_fill_fraction':float((filled[mask]==quantities[mask]).mean()),
            'total_executed_quantity':int(filled[mask].sum()),
            'quantity_weighted_fill_fraction':float(filled[mask].sum()/quantities[mask].sum())}
    raw_us=np.rint(tape.Time.to_numpy()*1e6).astype(np.int64)
    operations=tape.Operation.to_numpy()
    mask=(np.diff(raw_us)==1)&(operations[1:]=='Insert')
    rows=np.flatnonzero(mask)+1
    rows=rows[(tape.Volume.iloc[rows].to_numpy()==15)&(tape.Lifespan.iloc[rows].to_numpy()=='G')]
    for label,selection in [('after_cancel',operations[rows-1]=='Cancel'),
                             ('after_ioc',(operations[rows-1]=='Insert')&(tape.Lifespan.iloc[rows-1].to_numpy()=='F'))]:
        selected=rows[selection]
        j=tape.OrderId.iloc[selected].to_numpy()-x.OrderId.min()
        k=tape.OrderId.iloc[selected-1].to_numpy()-x.OrderId.min()
        same=x.Side.iloc[j].to_numpy()==x.Side.iloc[k].to_numpy()
        touch=np.where(x.Side.iloc[j].eq('B'),features[j,0],features[j,1])
        result['immediate_quantity15'][label]={
            'n':len(j),'same_side_as_prior_order':int(same.sum()),
            'at_current_same_side_touch':int((x.Price.iloc[j].to_numpy()==touch).sum()),
            'positive_target_queue':int((features[j,4]>0).sum()),
            'target_queue_quantiles':np.quantile(features[j,4],[0,.25,.5,.75,1]).tolist(),
            'first_half':int((x.Time.iloc[j]<3000).sum())}
        if label=='after_ioc':
            opposite_before=np.where(x.Side.iloc[k].eq('B'),features[k,1],features[k,0])
            old_quantity=np.where(x.Side.iloc[k].eq('B'),features[k,3],features[k,2])
            result['immediate_quantity15'][label].update(
                at_prior_opposite_touch=int((x.Price.iloc[j].to_numpy()==opposite_before).sum()),
                prior_ioc_executed_at_least_old_touch_quantity=int((filled[k]>=old_quantity).sum()))

    model=stats.lognorm(mark_fit['fit_median_sigma'][1],scale=mark_fit['fit_median_sigma'][0])
    selected=limit&((quantities<=20)|(quantities>=600))
    estimated_background=selected.sum()/(model.cdf(20.5)+model.sf(599.5))
    result['estimated_background_orders']=float(estimated_background)
    result['quantity_tail_checks']={}
    for name,mask,dist,exposure in [('background_limit',limit,model,estimated_background),
                                   ('ordinary_ioc',~limit&~x.meta,stats.lognorm(1.4,scale=60),int((~limit&~x.meta).sum()))]:
        values=quantities[mask]
        result['quantity_tail_checks'][name]={
            'exceedances':[{'at_least':threshold,'observed':int((values>=threshold).sum()),
                            'expected':float(exposure*dist.sf(threshold-.5))}
                           for threshold in [600,1000,2000,5000,10000,20000,50000]],
            'maximum':float(values.max()),
            'iid_model_maximum_cdf':float(np.exp(exposure*dist.logcdf(values.max()+.5)))}

    chains=find_chains(x.us.to_numpy(),x.Side.to_numpy(),limit,2000,x.Price.to_numpy())
    chain_mask=np.zeros(len(x),bool)
    for chain in chains:
        chain_mask[chain]=True
    result['unexplained_passive_mixture']={
        'exact_outward_chain_orders_including_pairs':int(chain_mask.sum()),
        'remaining_limits':int((limit&~chain_mask).sum()),
        'remaining_minus_estimated_background':float((limit&~chain_mask).sum()-estimated_background),
        'bands':[]}
    for lower,upper in [(1,20),(21,30),(31,40),(41,60),(61,100),(101,150),(151,200),
                         (201,250),(251,300),(301,400),(401,600),(601,100000)]:
        observed=int((limit&~chain_mask&(quantities>=lower)&(quantities<=upper)).sum())
        probability=model.cdf(upper+.5)-(model.cdf(lower-.5) if lower>1 else 0)
        expected=estimated_background*probability
        result['unexplained_passive_mixture']['bands'].append(
            {'lower':lower,'upper':upper,'observed':observed,'expected_background':float(expected),
             'excess':float(observed-expected)})

    states=replay['event_states']
    durations=np.diff(states[:,0])
    spread=states[:-1,2]-states[:-1,1]
    valid=np.isfinite(spread)
    result['native_time_weighted_book']={
        'seconds_with_both_sides':float(durations[valid].sum()),
        'seconds_without_both_sides':float(durations[~valid].sum()),
        'spread_duration_fractions':{str(int(s)):float(durations[valid&(spread==s)].sum()/durations[valid].sum())
                                     for s in [1,2,3,4,5]},
        'maximum_spread':float(np.nanmax(spread))}
    samples=replay['samples']
    result['native_50ms_queue_summary']={
        label:{'quantiles':np.quantile(samples[:,column],[.01,.1,.5,.9,.99]).tolist(),
               'mean':float(np.mean(samples[:,column]))}
        for label,column in [('bid_touch',3),('ask_touch',4),('bid_eight_ticks',5),('ask_eight_ticks',6)]}
    return result


def _excluded_blocks(width, starts, ends):
    index = np.arange(int(6000/width))
    allowed = np.ones(len(index), bool)
    for start, end in zip(starts, ends):
        allowed &= ~((index*width < end+10) & ((index+1)*width > start-1))
    return allowed


def _selected_clock(rows, ids, width, rate):
    block = (rows.Time//width).astype(int)
    selected = rows[block.isin(ids)]
    blocks = (selected.Time//width).astype(int).to_numpy()
    operational = np.searchsorted(ids, blocks)*width + selected.Time.to_numpy()%width
    gaps = np.diff(operational)
    original_gaps = np.diff(selected.Time.to_numpy())
    same = np.diff(blocks) == 0
    counts = np.bincount(np.searchsorted(ids, blocks), minlength=len(ids))
    return {'blocks': len(ids), 'events': len(selected),
            'rate': len(selected)/(len(ids)*width),
            'count_fano_ddof1': float(counts.var(ddof=1)/counts.mean()),
            'exponential_candidate_cdf_error': float(stats.kstest(gaps, 'expon', args=(0, 1/rate)).statistic),
            'within_block_gap_cdf_error': float(stats.kstest(original_gaps[same], 'expon', args=(0, 1/rate)).statistic),
            'cross_boundary_gap_fraction': float(1-same.mean()),
            'gap_cv': float(gaps.std()/gaps.mean()),
            'gap_lag_correlations': {str(k): float(np.corrcoef(gaps[:-k], gaps[k:])[0, 1])
                                     for k in [1, 2, 5, 10, 20]}}


def clock_robustness(x):
    starts, ends, _ = quiet_windows(x)
    ordinary = x[x.Lifespan.eq('F') & ~x.meta]
    output = {'placement_block_widths': {}}
    for width in [2, 5, 10, 20, 30, 60]:
        far = ordinary.touchdist.ge(2).groupby((ordinary.Time//width).astype(int)).mean()
        far = far.reindex(np.arange(int(6000/width)), fill_value=0)
        allowed = _excluded_blocks(width, starts, ends)
        output['placement_block_widths'][str(width)] = {
            name: _selected_clock(ordinary, far.index[mask].to_numpy(), width, rate)
            for name, mask, rate in [('calm', (far < .3) & allowed, 8),
                                     ('turbulent', (far > .6) & allowed, 12)]}
    g = x[x.Lifespan.eq('G') & x.Volume.le(20)]
    depth = np.where(g.Side.eq('B'), g.bid-g.Price, g.Price-g.ask)
    # A different population supplies these labels; they are still retrospective.
    far_g = pd.Series(depth >= 2, index=g.index).groupby((g.Time//10).astype(int)).mean()
    allowed = _excluded_blocks(10, starts, ends)
    output['passive_mark_labels'] = {
        name: _selected_clock(ordinary, far_g.index[mask].to_numpy(), 10, rate)
        for name, mask, rate in [('calm', (far_g < .12) & allowed, 8),
                                 ('turbulent', (far_g > .4) & allowed, 12)]}
    # Count-scale diagnostics retain the original 10-second IOC-mark labels.
    far = ordinary.touchdist.ge(2).groupby((ordinary.Time//10).astype(int)).mean()
    large_g = x.loc[x.Lifespan.eq('G') & x.Volume.ge(600), 'Time']
    output['count_scales'] = {}
    for width in [.1, .5, 1, 2, 5, 10]:
        edges = np.arange(0, 6000+width*.5, width)
        block = (edges[:-1]//10).astype(int)
        labels = far.reindex(block).to_numpy()
        f_counts = np.histogram(ordinary.Time, edges)[0]
        g_counts = np.histogram(large_g, edges)[0]
        output['count_scales'][str(width)] = {}
        for name, mask in [('calm', (labels < .3) & allowed[block]),
                            ('turbulent', (labels > .6) & allowed[block])]:
            f, g = f_counts[mask], g_counts[mask]
            output['count_scales'][str(width)][name] = {
                'bins': int(mask.sum()), 'ioc_fano_ddof0': float(f.var()/f.mean()),
                'large_limit_fano_ddof0': float(g.var()/g.mean()),
                'cross_stream_count_correlation': float(np.corrcoef(f, g)[0, 1])}
    return output


def _sign_summary(rows):
    sign = rows.Side.eq('B').to_numpy().astype(int)
    correlations = {str(k): float(np.corrcoef(sign[:-k], sign[k:])[0, 1])
                    for k in [1, 2, 5, 10, 20, 50, 100]}
    boundaries = np.r_[0, np.flatnonzero(np.diff(sign) != 0)+1, len(sign)]
    runs = np.diff(boundaries)[1:-1]  # Exclude the two boundary-censored runs.
    values, counts = np.unique(runs, return_counts=True)
    empirical = counts.cumsum()/counts.sum()
    def error(p):
        return float(max(abs(empirical-stats.geom.cdf(values, p)).max(),
                         abs(empirical-counts/counts.sum()-stats.geom.cdf(values-1, p)).max()))
    first = rows.Time.to_numpy() < 3000
    training = sign[first]
    testing = sign[~first]
    p_iid = training.mean()
    p_markov = np.array([training[1:][training[:-1] == state].mean() for state in [0, 1]])
    probabilities = p_markov[testing[:-1]]
    iid_loss = -(testing[1:]*np.log(p_iid) + (1-testing[1:])*np.log1p(-p_iid)).mean()
    markov_loss = -(testing[1:]*np.log(probabilities) + (1-testing[1:])*np.log1p(-probabilities)).mean()
    return {'n': len(sign), 'buy_fraction': float(sign.mean()),
            'buy_given_buy': float(sign[1:][sign[:-1] == 1].mean()),
            'buy_given_sell': float(sign[1:][sign[:-1] == 0].mean()),
            'lag_correlations': correlations,
            'stationary_first_order_markov_predicted_lag2': correlations['1']**2,
            'completed_runs': len(runs), 'max_completed_run': int(runs.max()),
            'fitted_run_stop_probability': float(1/runs.mean()),
            'fitted_geometric_run_cdf_error': error(1/runs.mean()),
            'geometric_half_run_cdf_error': error(.5),
            'first_half_buy_fraction': float(p_iid),
            'second_half_buy_fraction': float(testing.mean()),
            'first_parameters_second_period_iid_nll': float(iid_loss),
            'first_parameters_second_period_markov_nll': float(markov_loss)}


def side_statistics(x):
    ordinary = x.Lifespan.eq('F') & ~x.meta
    far = x.loc[ordinary, 'touchdist'].ge(2).groupby((x.Time[ordinary]//10).astype(int)).mean()
    labels = (x.Time//10).astype(int).map(far)
    starts, ends, _ = quiet_windows(x)
    allowed = _excluded_blocks(10, starts, ends)[(x.Time//10).astype(int)]
    selections = {'small_limits': x.Lifespan.eq('G') & x.Volume.le(20),
                  'all_limits': x.Lifespan.eq('G'), 'ordinary_ioc': ordinary,
                  'calm_ioc': ordinary & labels.lt(.3) & allowed,
                  'turbulent_ioc': ordinary & labels.gt(.6) & allowed,
                  'ioc_penetration_at_least_two': ordinary & x.touchdist.ge(2)}
    return {name: _sign_summary(x.loc[mask]) for name, mask in selections.items()}


def _episode_intervals(high):
    # Edge padding prevents morphology from inventing an end for a censored episode.
    padded = np.pad(high, 12, mode='edge')
    padded = binary_closing(padded, structure=np.ones(6))
    padded = binary_opening(padded, structure=np.ones(6))
    changes = np.diff(np.r_[False, padded[12:-12], False].astype(int))
    return np.flatnonzero(changes == 1), np.flatnonzero(changes == -1)


def turbulent_episode_sensitivity(x):
    ordinary = x[x.Lifespan.eq('F') & ~x.meta]
    total = np.histogram(ordinary.Time, np.arange(6001))[0]
    deep = np.histogram(ordinary.Time[ordinary.touchdist >= 2], np.arange(6001))[0]
    output = {}
    for smoothing in [3, 5, 10]:
        fraction = uniform_filter1d(deep.astype(float), smoothing) / np.maximum(
            uniform_filter1d(total.astype(float), smoothing), 1)
        for threshold in [.3, .4, .5]:
            starts, ends = _episode_intervals(fraction > threshold)
            duration = ends-starts
            censored = (starts == 0) | (ends == len(fraction))
            output[f'smooth_{smoothing}_threshold_{threshold}'] = {
                'episodes': len(starts), 'duration_mean': float(duration.mean()),
                'duration_median': float(np.median(duration)),
                'duration_min': int(duration.min()), 'duration_max': int(duration.max()),
                'duration_cv': float(duration.std()/duration.mean()),
                'total_seconds': int(duration.sum()), 'starts': starts.tolist(),
                'durations': duration.tolist(), 'boundary_censored': censored.tolist(),
                'complete_durations': duration[~censored].tolist()}
    # Detection imposes a six-second minimum: compare conditional integer masses.
    selected = np.array(output['smooth_5_threshold_0.4']['complete_durations'])
    values, counts = np.unique(selected, return_counts=True)
    empirical = counts.cumsum()/counts.sum()
    models = {}
    for family in ['exponential', 'gamma', 'weibull', 'lognormal']:
        def rv(parameters):
            if family == 'exponential':
                return stats.expon(scale=np.exp(parameters[0]))
            distribution = {'gamma': stats.gamma, 'weibull': stats.weibull_min,
                            'lognormal': stats.lognorm}[family]
            return distribution(np.exp(parameters[0]), scale=np.exp(parameters[1]))
        def loss(parameters):
            model = rv(parameters)
            mass = (model.sf(values-.5)-model.sf(values+.5))/model.sf(5.5)
            return float(-counts @ np.log(np.maximum(mass, 1e-300)))
        initial = [np.log(selected.mean())] if family == 'exponential' else [0, np.log(selected.mean())]
        fit = minimize(loss, initial, method='Nelder-Mead', options={'maxiter': 2000})
        if not fit.success:
            raise RuntimeError(f'Duration fit failed: {fit.message}')
        model = rv(fit.x)
        upper = 1-model.sf(values+.5)/model.sf(5.5)
        lower = 1-model.sf(values-.5)/model.sf(5.5)
        models[family] = {'shape_scale_or_scale': np.exp(fit.x).tolist(),
                          'cdf_error': float(max(abs(empirical-upper).max(),
                                                abs(empirical-counts/counts.sum()-lower).max())),
                          'negative_log_mass_per_episode': float(fit.fun/len(selected)),
                          'aic': float(2*len(fit.x)+2*fit.fun)}
    output['selected_detector_duration_fits_conditional_on_at_least_six_seconds'] = models
    output['duration_fit_complete_episode_count'] = len(selected)
    return output


def exact_clock_scan(x, tape):
    delays = [1, 2, 3, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 3000, 4000, 5000,
              10000, 20000, 50000, 100000, 200000, 250000, 500000, 1000000, 2000000]
    output = {'prespecified_delays_us': delays, 'pair_counts': {}}
    for label, mask in [('G', x.Lifespan.eq('G')), ('F', x.Lifespan.eq('F')),
                        ('ordinary_F', x.Lifespan.eq('F') & ~x.meta)]:
        times = x.us[mask].to_numpy()
        counts = {}
        for delay in delays:
            target = times+delay
            index = np.searchsorted(times, target)
            valid = index < len(times)
            counts[str(delay)] = int((times[index[valid]] == target[valid]).sum())
        local = np.histogram(times, np.arange(0, 6_000_000_001, 10_000_000))[0]
        counts['descriptive_local_random_microsecond_baseline'] = float(np.sum(local*(local-1))/10_000_000)
        output['pair_counts'][label] = counts
    raw_us = np.rint(tape.Time*1e6).to_numpy(np.int64)
    op = tape.Operation.to_numpy()
    output['adjacent_short_gap_operation_pairs'] = {}
    for gap in [1, 2, 3, 4, 5, 6]:
        indices = np.flatnonzero(np.diff(raw_us) == gap)+1
        output['adjacent_short_gap_operation_pairs'][str(gap)] = pd.Series(
            op[indices-1]+'->'+op[indices]).value_counts().to_dict()
    one_us = np.flatnonzero((np.diff(raw_us) == 1) & (op[1:] == 'Insert'))+1
    for previous in ['Insert', 'Cancel']:
        indices = one_us[op[one_us-1] == previous]
        q15 = indices[(tape.Volume.iloc[indices].to_numpy() == 15) &
                      (tape.Lifespan.iloc[indices].to_numpy() == 'G')]
        output[f'q15_limit_one_us_after_{previous.lower()}'] = len(q15)
    return output


def cancellation_joint(inserts, replay):
    """Return JSON-ready joint checks; replay is the extended native npz mapping.

    Requires full insertion alignment and meta (identified periodic IOC) flags.
    Uses printed cancellation time even after fills; it is not a resting lifetime.
    Placement strata are descriptive, not identified latent regimes.
    """
    x = inserts.copy().reset_index(drop=True)
    if len(replay['inserts']) != len(x):
        raise ValueError('Replay and insertion counts disagree')
    x['first_fill_time'] = replay['first_fill']
    x['full_fill_time'] = replay['full_fill']
    sign = np.where(x.Side.eq('B'), 1, -1)
    quotes = replay['inserts'][:, :2]
    x['birth_depth'] = (quotes.mean(axis=1) - x.Price.to_numpy()) * sign
    x['sign'] = sign
    x['cancel_time'] = x.Time + x.life
    x['qclass'] = np.where(x.Volume.le(20), 'small', 'large')
    ordinary = x.Lifespan.eq('G') & (x.Volume.le(20) | x.Volume.ge(600))
    result = {'ordinary_definition': 'G and (quantity<=20 or quantity>=600)',
              'after_fill': {}}
    for label, mask in [('all_limits', x.Lifespan.eq('G')), ('ordinary', ordinary)]:
        result['after_fill'][label] = {}
        for stamp in ['first_fill_time', 'full_fill_time']:
            filled = mask & x[stamp].notna()
            delay = (x.loc[filled & x.life.notna(), 'cancel_time']
                     - x.loc[filled & x.life.notna(), stamp]).to_numpy()
            result['after_fill'][label][stamp] = {
                'filled_orders': int(filled.sum()), 'with_printed_cancel': len(delay),
                'delay_quantiles_seconds': dict(zip(['p01', 'p10', 'p50', 'p90', 'p99', 'max'],
                    map(float, np.quantile(delay, [.01, .1, .5, .9, .99, 1])))),
                'cancel_within_50ms_fraction': float((delay <= .05).mean()),
            }

    f = x.loc[x.Lifespan.eq('F') & ~x.meta]
    fq = quotes[f.index]
    penetration = np.where(f.Side.eq('B'), f.Price.to_numpy() - fq[:, 1],
                            fq[:, 0] - f.Price.to_numpy())
    far_fraction = pd.Series(penetration >= 2, index=f.index).groupby((f.Time // 10).astype(int)).mean()
    marks = (x.Time // 10).astype(int).map(far_fraction)
    x['regime'] = np.where(marks.lt(.1), 'low', np.where(marks.gt(.6), 'high', 'mixed'))
    y = x.loc[ordinary & x.life.notna() & x.Time.lt(5940)].copy()
    y['depthbin'] = pd.cut(y.birth_depth, [-np.inf, 0, 1, 2, 4, 8, np.inf],
                           labels=['<=0', '0..1', '1..2', '2..4', '4..8', '>8'])
    y['born_bin'] = (y.Time // 10).astype(int)
    result['ordinary_complete_orders'] = len(y)

    # Compare fill-time residual life with same-birth-cohort survivors; leave target out.
    result['fill_time_residual_controls'] = {}
    for stamp in ['first_fill_time', 'full_fill_time']:
        actual, predicted, birth_times, fill_ages = [], [], [], []
        for _, g in y.groupby(['born_bin', 'Side', 'depthbin', 'qclass'], observed=True):
            target = g.loc[g[stamp].notna()]
            durations = np.sort(np.rint(g.life.to_numpy() * 1e6).astype(np.int64))
            ages = np.rint((target[stamp] - target.Time).to_numpy() * 1e6).astype(np.int64)
            residual = np.rint(target.life.to_numpy() * 1e6).astype(np.int64) - ages
            outcome = residual <= 50_000
            start = np.searchsorted(durations, ages, side='right')
            at_risk = len(durations) - start - 1
            cancels = (np.searchsorted(durations, ages + 50_000, side='right')
                       - start - outcome.astype(int))
            valid = at_risk >= 30
            actual.extend(outcome[valid])
            predicted.extend(cancels[valid] / at_risk[valid])
            birth_times.extend(target.Time.to_numpy()[valid])
            fill_ages.extend(ages[valid] / 1e6)
        actual, predicted = np.asarray(actual), np.asarray(predicted)
        birth_times, fill_ages = np.asarray(birth_times), np.asarray(fill_ages)
        out = {}
        masks = {'all': np.ones(len(actual), bool), 'first_3000s': birth_times < 3000,
                 '3000_to_5940s': birth_times >= 3000}
        for name, mask in masks.items():
            out[name] = {'n': int(mask.sum()), 'observed_cancel_next50ms': float(actual[mask].mean()),
                         'cohort_expected_cancel_next50ms': float(predicted[mask].mean())}
        result['fill_time_residual_controls'][stamp] = out

    # Restrict birth depth and actual resting status before comparing current distance.
    states = replay['event_states']
    times, mids = states[:, 0], states[:, 1:].mean(axis=1)
    result['resting_landmark_risk'] = []
    for age in [.05, .1, .2, .4, .8]:
        a = y.loc[y.life.gt(age) & y.birth_depth.gt(0) & y.birth_depth.le(1)].copy()
        query = a.Time.to_numpy() + age
        resting = a.full_fill_time.isna().to_numpy() | (a.full_fill_time.to_numpy() > query)
        a = a.loc[resting]
        query = query[resting]
        idx = np.searchsorted(times, query, side='right') - 1
        good = (idx >= 0) & np.isfinite(mids[np.maximum(idx, 0)])
        a = a.iloc[np.flatnonzero(good)]
        depth = (mids[idx[good]] - a.Price.to_numpy()) * a.sign.to_numpy()
        a['current_depth'] = pd.cut(depth, [-np.inf, 0, 1, 2, 4, 8, np.inf],
                                    labels=['<=0', '0..1', '1..2', '2..4', '4..8', '>8'])
        a['outcome'] = a.life.le(age + .05)
        for (regime, distance), g in a.groupby(['regime', 'current_depth'], observed=True):
            if regime == 'mixed' or len(g) < 100:
                continue
            result['resting_landmark_risk'].append({
                'age_seconds': age, 'birth_regime': regime, 'current_depth': str(distance),
                'n': len(g), 'cancel_probability_next50ms': float(g.outcome.mean()),
            })

    # Same-price pairs, compared with shuffled lifetimes preserving coarse birth covariates.
    y = y.reset_index(drop=True)
    y['idx'] = np.arange(len(y))
    sorted_y = y.sort_values(['Side', 'Price', 'Time'])
    previous = sorted_y.groupby(['Side', 'Price']).idx.shift()
    gap = sorted_y.groupby(['Side', 'Price']).Time.diff()
    valid = previous.notna() & gap.between(.05, 1)
    left = sorted_y.loc[valid, 'idx'].to_numpy()
    right = previous[valid].to_numpy().astype(int)
    birth, life = y.Time.to_numpy(), y.life.to_numpy()

    def pair_stats(durations):
        delta = np.abs(birth[left] + durations[left] - birth[right] - durations[right])
        longer = (durations[left] > 1) & (durations[right] > 1)
        return {'n_pairs': len(delta), 'cancel_within10ms_fraction': float((delta < .01).mean()),
                'both_life_gt1s_pairs': int(longer.sum()),
                'both_life_gt1s_cancel_within50ms_fraction': float((delta[longer] < .05).mean()),
                'pair_log_lifetime_correlation': float(np.corrcoef(np.log(durations[left]),
                                                                  np.log(durations[right]))[0, 1])}

    groups = pd.MultiIndex.from_arrays([(y.Time // 1).astype(int), y.Side,
                                        y.birth_depth.fillna(999).round(1)]).factorize()[0]
    base = np.argsort(groups, kind='stable')
    rng = np.random.default_rng(1873)
    result['same_price_cancel_pairs'] = {'observed': pair_stats(life), 'permutations': []}
    for _ in range(5):
        shuffled = life.copy()
        shuffled[base] = life[np.lexsort((rng.random(len(y)), groups))]
        result['same_price_cancel_pairs']['permutations'].append(pair_stats(shuffled))
    return result


def cancellation_extra_controls(inserts, replay):
    x = inserts.copy().reset_index(drop=True)
    quotes = replay['inserts'][:, :2]
    x['birth_depth'] = (quotes.mean(axis=1) - x.Price) * np.where(x.Side.eq('B'), 1, -1)
    x['full_fill_time'], x['first_fill_time'] = replay['full_fill'], replay['first_fill']
    x['queuebin'] = pd.cut(replay['inserts'][:, 4], [-1, 200, 600, 1500, np.inf])
    x['spread1'] = quotes[:, 1] - quotes[:, 0] == 1
    f = x.loc[x.Lifespan.eq('F') & ~x.meta]
    far = f.touchdist.ge(2).groupby((f.Time // 10).astype(int)).mean()
    x['high_penetration'] = (x.Time // 10).astype(int).map(far).gt(.6)
    x = x.loc[x.Lifespan.eq('G') & x.life.notna() & x.Time.lt(5940)
              & (x.Volume.le(20) | x.Volume.ge(600))].copy()
    x['born_bin'] = (x.Time // 10).astype(int)
    x['depthbin'] = pd.cut(x.birth_depth, [-np.inf, 0, 1, 2, 4, 8, np.inf])
    x['qclass'] = x.Volume.ge(600)
    result = {'post_fill_queue_controls': {}}
    for extras in [['queuebin'], ['queuebin', 'spread1']]:
        observed, expected = [], []
        keys = ['born_bin', 'Side', 'depthbin', 'qclass'] + extras
        for _, g in x.groupby(keys, observed=True):
            target = g.loc[g.full_fill_time.notna()]
            life = np.sort(np.rint(g.life.to_numpy() * 1e6).astype(np.int64))
            age = np.rint((target.full_fill_time - target.Time).to_numpy() * 1e6).astype(np.int64)
            outcome = np.rint(target.life.to_numpy() * 1e6).astype(np.int64) - age <= 50_000
            start = np.searchsorted(life, age, side='right')
            n = len(life) - start - 1
            k = np.searchsorted(life, age + 50_000, side='right') - start - outcome
            valid = n >= 30
            observed.extend(outcome[valid])
            expected.extend(k[valid] / n[valid])
        result['post_fill_queue_controls']['+'.join(extras)] = {
            'n': len(observed), 'observed_cancel_next50ms': float(np.mean(observed)),
            'cohort_expected_cancel_next50ms': float(np.mean(expected)),
        }
    states = replay['event_states']
    t, m = states[:, 0], states[:, 1:].mean(axis=1)
    y = x.loc[x.Volume.le(20) & x.birth_depth.gt(0) & x.birth_depth.le(1) & x.high_penetration]
    result['not_yet_filled_small_order_risk'] = []
    for age in [.1, .4]:
        a = y.loc[y.life.gt(age) & (y.first_fill_time.isna() | y.first_fill_time.gt(y.Time + age))].copy()
        index = np.searchsorted(t, a.Time + age, side='right') - 1
        good = (index >= 0) & np.isfinite(m[np.maximum(index, 0)])
        a = a.iloc[np.flatnonzero(good)]
        depth = (m[index[good]] - a.Price) * np.where(a.Side.eq('B'), 1, -1)
        a['depth'] = pd.cut(depth, [-np.inf, 0, 1, 2, 4, 8, np.inf])
        a['outcome'] = a.life.le(age + .05)
        for distance, g in a.groupby('depth', observed=True):
            result['not_yet_filled_small_order_risk'].append({
                'age_seconds': age, 'current_depth': str(distance), 'n': len(g),
                'cancel_probability_next50ms': float(g.outcome.mean()),
            })
    return result


def fresh_quote_lean(frame):
    sign = np.where(frame.Side == 'B', 1, -1)
    depth = sign * (np.where(sign == 1, frame.bid, frame.ask) - frame.Price)
    small = frame.Lifespan.eq('G') & frame.Volume.le(20)
    grouped = pd.DataFrame({'bin': frame.us[small] // 200_000,
                            'side': frame.Side[small], 'depth': depth[small]}).groupby(
                                ['bin', 'side']).depth.agg(['mean', 'count'])
    mean, count = grouped['mean'].unstack(), grouped['count'].unstack()
    return (mean.A - mean.B).where((count.A >= 3) & (count.B >= 3)).dropna()


def _without_quiet(start, end, quiet_starts, quiet_ends):
    keep = np.ones(len(start), dtype=bool)
    for lower, upper in zip(quiet_starts, quiet_ends):
        keep &= ~((end >= lower - 1) & (start <= upper + 10))
    return keep


def side_given_lean(frame, lean, quiet_starts, quiet_ends):
    observed_lean = (frame.us // 200_000 - 1).map(lean).to_numpy()
    valid = np.isfinite(observed_lean) & _without_quiet(
        frame.Time.to_numpy(), frame.Time.to_numpy(), quiet_starts, quiet_ends)
    result = {}
    for label, selection in [('small_limit', frame.Lifespan.eq('G') & frame.Volume.le(20)),
                              ('ordinary_ioc', frame.Lifespan.eq('F') & ~frame.meta)]:
        selected = selection.to_numpy() & valid
        x = observed_lean[selected]
        y = frame.Side.eq('B').to_numpy()[selected]
        time = frame.Time.to_numpy()[selected]
        first = time < 3000
        models = {}
        links = [('logistic', special.expit)]
        if label == 'ordinary_ioc':
            links += [('probit', special.ndtr),
                      ('linear_clipped', lambda value: np.clip(.5 + value, .01, .99))]
        for name, link in links:
            def loss(parameters, mask):
                probability = link(parameters[0] + parameters[1] * x[mask])
                return -np.mean(y[mask] * np.log(np.maximum(probability, 1e-15))
                                + (1-y[mask]) * np.log(np.maximum(1-probability, 1e-15)))

            parameters = {}
            for part, mask in [('all', np.ones(len(x), bool)), ('first', first), ('second', ~first)]:
                fit = optimize.minimize(lambda p: loss(p, mask), [0, 0])
                if not fit.success:
                    raise RuntimeError(f'Side fit {name}/{part} failed: {fit.message}')
                parameters[part] = fit.x.tolist()
            models[name] = {'parameters': parameters,
                            'negative_log_probability': float(loss(parameters['all'], np.ones(len(x), bool))),
                            'second_half_log_loss_using_first_fit': float(loss(parameters['first'], ~first))}
        result[label] = {'n': len(x), 'buy_fraction': float(y.mean()), 'models': models}
        if label == 'ordinary_ioc':
            probability = np.clip(.5 + .05*x, .01, .99)
            residual = y - probability
            correlations = {}
            for lag in [1, 2, 3, 5, 10, 20]:
                close = time[lag:] - time[:-lag] < max(2, lag*.3)
                correlations[str(lag)] = {
                    'raw': float(np.corrcoef(y[:-lag][close], y[lag:][close])[0, 1]),
                    'residual': float(np.corrcoef(residual[:-lag][close], residual[lag:][close])[0, 1])}
            result[label]['fixed_linear_candidate'] = {
                'p_buy': 'clip(0.5 + 0.05*lean, 0.01, 0.99)',
                'log_loss': float(-np.mean(y*np.log(probability)+(1-y)*np.log1p(-probability))),
                'brier_score': float(np.mean(residual**2)), 'coin_brier_score': .25,
                'lag_correlations': correlations}
    return result


def native_lean_response(lean, samples, quiet_starts, quiet_ends):
    time = (lean.index.to_numpy()+1) * .2
    x = lean.to_numpy()
    native_time = samples[:, 0]
    native_mid = samples[:, 1:3].mean(axis=1)

    def mid_at(target):
        index = np.searchsorted(native_time, target+1e-8, side='right') - 1
        return native_mid[np.clip(index, 0, len(native_mid)-1)]

    now = mid_at(time)
    rows = []
    horizons = [.05, .1, .2, .5, 1, 1.5, 2, 3, 5, 7.5, 10, 15, 20, 30, 60]
    for horizon in horizons:
        change = mid_at(time+horizon) - now
        finite = np.isfinite(change) & (time+horizon < native_time[-1])
        clean = finite & _without_quiet(time-.2, time+horizon, quiet_starts, quiet_ends)
        row = {'horizon_seconds': horizon}
        for name, mask in [('all', finite), ('without_quiet', clean)]:
            vx, vy, vt = x[mask], change[mask], time[mask]
            first = vt < 3000
            fit = np.polyfit(vx, vy, 1)
            fit_first = np.polyfit(vx[first], vy[first], 1)
            fit_second = np.polyfit(vx[~first], vy[~first], 1)
            predicted = np.polyval(fit_first, vx[~first])
            score = 1 - np.mean((vy[~first]-predicted)**2)/np.mean((vy[~first]-vy[first].mean())**2)
            row[name] = {'n': len(vx), 'slope': float(fit[0]), 'intercept': float(fit[1]),
                          'correlation': float(np.corrcoef(vx, vy)[0, 1]),
                          'first_half_slope': float(fit_first[0]),
                          'second_half_slope': float(fit_second[0]),
                          'second_half_r2_against_first_half_mean': float(score)}
        rows.append(row)
    horizon = np.array([row['horizon_seconds'] for row in rows if row['horizon_seconds'] <= 20])
    first = np.array([row['without_quiet']['first_half_slope'] for row in rows if row['horizon_seconds'] <= 20])
    second = np.array([row['without_quiet']['second_half_slope'] for row in rows if row['horizon_seconds'] <= 20])
    shapes = {}
    for name, model, initial, bounds in [
        ('permanent_plateau', lambda h, a, tau: a*(-np.expm1(-h/tau)),
         [3, 1], ([0, .01], [20, 100])),
        ('transient', lambda h, a, fast, slow: a*(-np.expm1(-h/fast))*np.exp(-h/slow),
         [5, 2, 20], ([0, .01, .1], [30, 100, 1000])),
    ]:
        fit = optimize.least_squares(lambda p: model(horizon, *p)-first, initial, bounds=bounds)
        if not fit.success:
            raise RuntimeError(f'{name} response fit failed')
        predicted = model(horizon, *fit.x)
        shapes[name] = {'parameters': fit.x.tolist(),
                       'first_half_slope_rmse': float(np.sqrt(np.mean((predicted-first)**2))),
                       'second_half_slope_rmse': float(np.sqrt(np.mean((predicted-second)**2)))}
    return {'horizons': rows, 'response_shapes_fit_on_first_half': shapes}


def native_horizon_moments(samples, quiet_starts, quiet_ends):
    time, mid = samples[:, 0], samples[:, 1:3].mean(axis=1)
    step = float(np.median(np.diff(time)))
    if not np.allclose(np.diff(time), step):
        raise ValueError('Native moment samples must be on a uniform grid')
    rows = []
    for horizon in [.05, .1, .2, .5, 1, 2, 5, 10, 20, 30, 60]:
        lag = round(horizon/step)
        change = mid[lag:]-mid[:-lag]
        finite = np.isfinite(change)
        clean = finite & _without_quiet(time[:-lag], time[:-lag]+horizon, quiet_starts, quiet_ends)
        row = {'horizon_seconds': horizon}
        for label, mask in [('all', finite), ('without_quiet', clean)]:
            values = change[mask]
            nonoverlap, selected = change[::lag], mask[::lag]
            pairs = selected[:-1] & selected[1:]
            row[label] = {'n': len(values), 'standard_deviation': float(values.std()),
                           'zero_fraction': float((values == 0).mean()),
                           'excess_kurtosis': float(stats.kurtosis(values)),
                           'absolute_return_q99': float(np.quantile(abs(values), .99)),
                           'nonoverlapping_lag1_correlation':
                               float(np.corrcoef(nonoverlap[:-1][pairs], nonoverlap[1:][pairs])[0, 1])}
        rows.append(row)
    return rows


def ioc_target_response(frame, event_states, quiet_starts, quiet_ends):
    """Control for immediate matching impact, IOC direction, and prior passive flow.

    IOC limit prices are research-only tape fields, not strategy-feed observables.
    Quiet exclusions use the future response interval; also return unfiltered rows.
    """
    lean = fresh_quote_lean(frame)
    ioc = frame.loc[frame.Lifespan.eq('F') & ~frame.meta].copy()
    ioc['previous_lean'] = (ioc.us // 200_000 - 1).map(lean)
    time = ioc.Time.to_numpy()
    sign = np.where(ioc.Side == 'B', 1, -1)
    state_time = event_states[:, 0]
    state_mid = event_states[:, 1:3].mean(axis=1)

    def post_mid_at(target):
        # A nanosecond tolerance handles float conversion but cannot include a +1us event.
        index = np.searchsorted(state_time, target+1e-9, side='right')-1
        return state_mid[np.clip(index, 0, len(state_mid)-1)]

    now = post_mid_at(time)
    raw_limit_offset = ioc.Price.to_numpy()-now
    previous_lean = ioc.previous_lean.to_numpy()
    rows = []
    for horizon in [.05, .1, .2, .5, 1, 2, 3, 5]:
        change = post_mid_at(time+horizon)-now
        finite = (np.isfinite(change) & np.isfinite(raw_limit_offset)
                  & np.isfinite(previous_lean) & ioc.touchdist.ge(2).to_numpy()
                  & (time+horizon < state_time[-1]))
        clean = finite & _without_quiet(time, time+horizon, quiet_starts, quiet_ends)
        row = {'horizon_seconds': horizon}
        for label, selected in [('all', finite), ('without_quiet', clean)]:
            first = time[selected] < 3000
            y = change[selected]
            side = sign[selected]
            price = raw_limit_offset[selected]
            flow = previous_lean[selected]
            models = {}
            for name, columns, names in [
                ('nominal_target_only', [price-.5*side], ['limit_minus_half_tick_minus_postmid']),
                ('side_only', [side], ['side']),
                ('lean_only', [flow], ['lean']),
                ('side_and_price', [side, price], ['side', 'limit_minus_postmid']),
                ('side_and_lean', [side, flow], ['side', 'lean']),
                ('side_lean_price', [side, flow, price], ['side', 'lean', 'limit_minus_postmid']),
            ]:
                features = np.column_stack([np.ones(len(y)), *columns])
                fit_first = np.linalg.lstsq(features[first], y[first], rcond=None)[0]
                fit_second = np.linalg.lstsq(features[~first], y[~first], rcond=None)[0]
                predicted = features[~first] @ fit_first
                mse = np.mean((y[~first]-predicted)**2)
                score = 1-mse/np.mean((y[~first]-y[first].mean())**2)
                models[name] = {'feature_names': ['intercept', *names],
                                'first_half_coefficients': fit_first.tolist(),
                                'second_half_coefficients': fit_second.tolist(),
                                'second_half_r2': float(score),
                                'second_half_rmse_ticks': float(np.sqrt(mse))}
            row[label] = {'n': int(selected.sum()), 'models': models}
        rows.append(row)
    return rows


def dynamics_statistics(frame, samples, quiet_starts, quiet_ends, event_states=None):
    lean = fresh_quote_lean(frame)
    result = {
        'lean_definition': 'Mean ask depth minus mean bid depth among q<=20 limits in preceding complete 200ms bin; >=3 observations per side.',
        'sides_given_causal_lean': side_given_lean(frame, lean, quiet_starts, quiet_ends),
        'causal_lean_response': native_lean_response(lean, samples, quiet_starts, quiet_ends),
        'native_return_horizon_moments': native_horizon_moments(samples, quiet_starts, quiet_ends),
    }
    if event_states is not None:
        result['post_impact_ioc_price_response'] = ioc_target_response(
            frame, event_states, quiet_starts, quiet_ends)
    return result


def write_joint_figure(result):
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots

    figure=make_subplots(rows=2,cols=2,subplot_titles=[
        'Direction persistence: fair passive flow vs persistent IOC flow',
        'Future price response to preceding passive-order lean',
        'Cancellation after full fill: matched-cohort comparison',
        'Clock rates under different regime block widths'])
    for name in ['small_limits','ordinary_ioc','ioc_penetration_at_least_two']:
        values=result['signs'][name]['lag_correlations']
        figure.add_trace(go.Scatter(x=list(map(int,values)),y=list(values.values()),
                                   mode='lines+markers',name=name),row=1,col=1)
    figure.update_xaxes(type='log',title_text='Order lag',row=1,col=1)
    responses=result['dynamics']['causal_lean_response']['horizons']
    for label,key in [('First half','first_half_slope'),('Second half','second_half_slope')]:
        figure.add_trace(go.Scatter(x=[r['horizon_seconds'] for r in responses],
                                   y=[r['without_quiet'][key] for r in responses],
                                   name=label+' price response',mode='lines+markers'),row=1,col=2)
    figure.update_xaxes(type='log',title_text='Horizon (seconds), quiet windows excluded',row=1,col=2)
    comparisons=result['cancellations']['fill_time_residual_controls']['full_fill_time']
    for label,key in [('Observed','observed_cancel_next50ms'),('Matched cohort','cohort_expected_cancel_next50ms')]:
        figure.add_trace(go.Bar(x=list(comparisons),y=[100*v[key] for v in comparisons.values()],
                               name=label+' cancel within 50ms'),row=2,col=1)
    figure.update_yaxes(title_text='Percent',row=2,col=1)
    for state in ['calm','turbulent']:
        widths=result['clock_robustness']['placement_block_widths']
        figure.add_trace(go.Scatter(x=list(map(int,widths)),y=[v[state]['rate'] for v in widths.values()],
                                   mode='lines+markers',name=state+' IOC rate'),row=2,col=2)
    figure.update_xaxes(title_text='Regime block width (seconds)',row=2,col=2)
    figure.update_yaxes(title_text='Orders / second',row=2,col=2)
    figure.update_layout(template='plotly_white',height=950,width=1250,
                         title='Round 4 joint diagnostics — conditional, exploratory evidence',
                         legend=dict(orientation='h',y=-.15),margin=dict(b=180))
    path=Path(__file__).parent/'logs/round4-joint-statistics.html'
    path.parent.mkdir(exist_ok=True)
    figure.write_html(path,include_plotlyjs=True)


def self_check():
    # Deterministic quantiles check rounding/clamping and the selected-tail normalizer.
    for selected, median, sigma in [(False, 60, 1.4), (True, 14.28, 1.8)]:
        model=stats.lognorm(sigma,scale=median)
        p=(np.arange(20000)+.5)/20000
        if selected:
            low_mass=model.cdf(20.5)
            target=p*(low_mass+model.sf(599.5))
            p=np.where(target<low_mass,target,model.cdf(599.5)+target-low_mass)
        sample=np.maximum(1,np.rint(model.ppf(p))).astype(np.int64)
        if selected:
            assert np.all((sample<=20)|(sample>=600))
        q,counts=np.unique(sample,return_counts=True)
        theta,_=fit_log_hist(q,counts,selected)
        assert np.allclose(np.exp(theta),[median,sigma],rtol=.002)
    starts,ends=_episode_intervals(np.r_[np.zeros(20,bool),np.ones(20,bool)])
    assert np.array_equal(starts,[20]) and np.array_equal(ends,[40])
    assert np.array_equal(_without_quiet(np.array([0,2,20]),np.array([.1,3,21]),
                                         np.array([3]),np.array([6])),[True,False,True])


def load_native_observations(observer_factory=None):
    """Replay the original tape, optionally capturing additional pre-event book state."""
    path=Path(__file__).parent/'data/round4_public.csv'
    tape=pd.read_csv(path)
    x=tape.loc[tape.Operation.eq('Insert')].copy().reset_index(drop=True)
    if not np.all(np.diff(x.OrderId)==1):
        raise ValueError('Native order-array mapping requires consecutive insertion IDs')
    x['us']=np.rint(x.Time*1e6).astype(np.int64)
    if not np.all(np.diff(x.us)>0):
        raise ValueError('Expected strictly increasing microsecond insertion times')
    x['life']=x.OrderId.map(tape.loc[tape.Operation.eq('Cancel')].set_index('OrderId').Time)-x.Time
    x['meta']=False
    for chain in find_chains(x.us.to_numpy(),x.Side.to_numpy(),x.Lifespan.eq('F')&x.Volume.eq(160),500000):
        if len(chain)>=3:
            x.loc[chain,'meta']=True
    observer=observer_factory(x) if observer_factory is not None else None
    probe=ExtendedProbe(x.Volume.to_numpy(),int(x.OrderId.min()),len(tape),observer)
    probe.run(path)
    if probe.event_index!=len(tape) or len(probe.insert_features)!=len(x):
        raise RuntimeError('Native replay and CSV row counts disagree')
    replay={'inserts':np.asarray(probe.insert_features),'cancels':np.asarray(probe.cancel_features),
            'samples':np.asarray(probe.samples),'event_states':probe.event_states,
            'first_fill':probe.first_fill,'last_fill':probe.last_fill,
            'full_fill':probe.full_fill,'filled':probe.filled}
    x[['bid','ask']]=replay['inserts'][:,:2]
    x['mid']=(x.bid+x.ask)/2
    x['spread']=x.ask-x.bid
    x['touchdist']=np.where(x.Side.eq('B'),x.Price-x.ask,x.bid-x.Price)
    return x,tape,replay,observer


def main():
    self_check()
    x,tape,replay,_=load_native_observations()
    lean=fresh_quote_lean(x)
    prefix=fresh_quote_lean(x.loc[x.us<10_000_000])
    assert np.allclose(prefix.to_numpy(),lean.reindex(prefix.index).to_numpy())
    starts,ends,_=quiet_windows(x)
    marks=mark_validation(x)
    result={'uncertainty_and_transfer':marks,
            'liquidity_and_accounting':liquidity_checks(x,tape,replay,marks['passive_tails']),
            'clock_robustness':clock_robustness(x),'signs':side_statistics(x),
            'turbulent_episodes':turbulent_episode_sensitivity(x),
            'exact_clock_scan':exact_clock_scan(x,tape),
            'cancellations':cancellation_joint(x,replay),
            'cancellation_controls':cancellation_extra_controls(x,replay),
            'dynamics':dynamics_statistics(x,replay['samples'],starts,ends,replay['event_states'])}
    write_joint_figure(result)
    print(json.dumps(result,indent=2,allow_nan=False))


if __name__=='__main__':
    main()
