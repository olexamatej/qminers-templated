"""Fit candidate Round 4 sampling laws against the original tape.

Run: uv run python round4_statistics.py > /tmp/round4-statistics.json
Uses the native replay and installed numerical libraries; no market data is generated.
All regime labels and time-window checks are exploratory, not untouched holdouts.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize, stats
from scipy.ndimage import uniform_filter1d, binary_closing
from scipy.optimize import minimize, minimize_scalar
from scipy.special import gammaln, ndtr

from round4_forensics import ReplayProbe, find_chains



def discrete_fit(values, family='lognormal', shift=0.5, tails=False):
    q, counts = np.unique(np.asarray(values), return_counts=True)
    upper = q + shift
    lower = np.where(q == 1, 0, q - 1 + shift)
    def distribution(parameters):
        if family == 'lognormal':
            return stats.lognorm(np.exp(parameters[1]), scale=np.exp(parameters[0]))
        if family == 'gamma':
            return stats.gamma(np.exp(parameters[0]), scale=np.exp(parameters[1]))
        if family == 'weibull':
            return stats.weibull_min(np.exp(parameters[0]), scale=np.exp(parameters[1]))
        return stats.expon(scale=np.exp(parameters[0]))
    def selection_probability(dist):
        return dist.cdf(20 + shift) + dist.sf(599 + shift) if tails else 1.0
    def objective(parameters):
        dist = distribution(parameters)
        cdf = dist.cdf(upper)
        mass = np.where(cdf < 0.5, cdf - dist.cdf(lower), dist.sf(lower) - dist.sf(upper))
        return -float(counts @ np.log(np.maximum(mass, 1e-300) / selection_probability(dist)))
    initial = {'lognormal': [np.log(np.median(values)), np.log(1.5)],
               'gamma': [np.log(0.5), np.log(np.mean(values) * 2)],
               'weibull': [np.log(0.6), np.log(np.median(values) * 2)],
               'exponential': [np.log(np.mean(values))]}[family]
    fit = minimize(objective, initial, method='Nelder-Mead',
                   options={'maxiter': 1000, 'xatol': 1e-7, 'fatol': 1e-5})
    if not fit.success:
        raise RuntimeError(f'{family} size fit: {fit.message}')
    dist = distribution(fit.x)
    def conditional_cdf(edge):
        cdf = dist.cdf(edge)
        if tails:
            gap_mass = dist.cdf(599 + shift) - dist.cdf(20 + shift)
            cdf = np.where(edge > 20 + shift, cdf - gap_mass, cdf)
        return cdf / selection_probability(dist)
    empirical = np.cumsum(counts) / counts.sum()
    discrepancy = max(np.max(abs(empirical - conditional_cdf(upper))),
                      np.max(abs(empirical - counts / counts.sum() - conditional_cdf(lower))))
    parameters = dict(zip(['log_mean', 'log_sigma'] if family == 'lognormal' else
                          ['log_shape', 'log_scale'] if family != 'exponential' else ['log_scale'],
                          fit.x.tolist()))
    if family == 'lognormal':
        parameters = {'median': float(np.exp(fit.x[0])), 'sigma': float(np.exp(fit.x[1]))}
    else:
        parameters = {key.removeprefix('log_'): float(np.exp(value)) for key, value in parameters.items()}
    return {'n': int(counts.sum()), 'parameters': parameters, 'cdf_error': float(discrepancy),
            'nll_per_order': fit.fun / int(counts.sum()),
            'implied_unselected_count': int(round(counts.sum() / selection_probability(dist)))}


def uniform_ratio_cdf(r, n, width):
    lo, hi = 1 - width, 1 + width
    r = np.clip(r, 1, hi / lo)
    return np.clip((r - 1)**(n - 1) * (hi**n / r**(n - 1) - lo**n) / (hi - lo)**n, 0, 1)


def ecdf_error(model_at_sorted_values):
    n = len(model_at_sorted_values)
    return float(max(np.max(np.arange(1, n+1)/n - model_at_sorted_values),
                     np.max(model_at_sorted_values - np.arange(n)/n)))


def quantity_statistics(x):
    ioc = x.Lifespan.eq('F')
    ordinary = x.loc[ioc & ~x.meta]
    result = {'ordinary_ioc': {family: discrete_fit(ordinary.Volume, family)
                              for family in ['lognormal', 'gamma', 'weibull', 'exponential']}}
    result['ordinary_ioc']['floor_lognormal'] = discrete_fit(ordinary.Volume, shift=1.0)
    far = ordinary.touchdist.ge(2).groupby((ordinary.Time // 10).astype(int)).mean()
    labels = (ordinary.Time // 10).astype(int).map(far)
    result['ordinary_ioc_stability'] = {
        name: discrete_fit(ordinary.loc[mask, 'Volume']) for name, mask in [
            ('buy', ordinary.Side.eq('B')), ('sell', ordinary.Side.eq('A')),
            ('low_penetration', labels < .3), ('high_penetration', labels > .6)]}
    result['ordinary_ioc_dependence'] = {
        'lag1_log_size_correlation': float(np.corrcoef(np.log(ordinary.Volume.iloc[:-1]),
                                                       np.log(ordinary.Volume.iloc[1:]))[0, 1]),
        'size_next_gap_spearman': float(stats.spearmanr(ordinary.Volume.iloc[:-1], np.diff(ordinary.Time)).statistic),
        'size_aggressiveness_spearman': float(stats.spearmanr(ordinary.Volume, ordinary.touchdist,
                                                            nan_policy='omit').statistic)}
    passive = x.loc[~ioc]
    tails = passive[(passive.Volume <= 20) | (passive.Volume >= 600)]
    result['passive_tail_fit'] = {
        family: discrete_fit(tails.Volume, family, tails=True)
        for family in ['lognormal', 'gamma', 'weibull', 'exponential']}
    result['passive_tail_fit']['floor_lognormal'] = discrete_fit(
        tails.Volume, shift=1.0, tails=True)
    result['passive_tail_halves'] = {label: discrete_fit(tails.loc[mask, 'Volume'], tails=True)
        for label, mask in [('first', tails.Time < 3000), ('second', tails.Time >= 3000)]}
    result['passive_tail_1000s'] = [discrete_fit(a.Volume, tails=True)
                                  for _, a in tails.groupby((tails.Time // 1000).astype(int))]
    chains = [c for c in find_chains(x.us.to_numpy(), x.Side.to_numpy(), ~ioc,
                                    2000, x.Price.to_numpy()) if len(c) >= 3]
    quantities = x.Volume.to_numpy()
    ratios = np.array([max(quantities[c]) / min(quantities[c]) for c in chains])
    lengths = np.array([len(c) for c in chains])
    times = x.Time.to_numpy()[[c[0] for c in chains]]
    ladder = {}
    for name, mask in [('all', np.ones(len(chains), bool)), ('first', times < 3000),
                       ('second', times >= 3000)]:
        r = np.sort(ratios[mask])
        counts = pd.Series(lengths[mask]).value_counts(normalize=True)
        empirical = (np.arange(len(r)) + 0.5) / len(r)
        def cdf(width):
            return sum(weight * uniform_ratio_cdf(r, int(n), width) for n, weight in counts.items())
        fit = minimize_scalar(lambda width: np.mean((cdf(width) - empirical)**2),
                              bounds=(0.15, 0.35), method='bounded')
        ladder[name] = {'batches': len(r), 'fitted_width': float(fit.x),
                        'candidate_width': 0.25,
                        'candidate_cdf_error': ecdf_error(cdf(0.25)),
                        'fitted_cdf_error': ecdf_error(cdf(fit.x)),
                        'ratio_above_1_7': int(sum(r > 1.7))}
    # A simulated reference distribution, not simulated market data. Same batch lengths.
    rng = np.random.default_rng(9001)
    counts = pd.Series(lengths).value_counts(normalize=True).sort_index()
    ranges = np.sort(np.concatenate([np.ptp(rng.standard_normal((round(weight * 200_000), int(n))), axis=1)
                                     for n, weight in counts.items()]))
    r = np.sort(ratios)
    empirical = (np.arange(len(r)) + 0.5) / len(r)
    def lognormal_cdf(sigma):
        return np.searchsorted(ranges, np.log(r) / sigma, side='right') / len(ranges)
    fit = minimize_scalar(lambda sigma: np.mean((lognormal_cdf(sigma) - empirical)**2),
                          bounds=(0.05, 0.3), method='bounded')
    ladder['lognormal_competitor'] = {
        'fitted_sigma': float(fit.x), 'cdf_error': ecdf_error(lognormal_cdf(fit.x)),
        'simulation_draws': len(ranges),
        'predicted_fraction_ratio_above_1_7': float(1 - np.searchsorted(ranges, np.log(1.7) / fit.x) / len(ranges))}
    ladder['uniform_candidate_by_length'] = {}
    for n in range(3, 7):
        r = np.sort(ratios[lengths == n])
        ladder['uniform_candidate_by_length'][str(n)] = {
            'batches': len(r),
            'cdf_error': ecdf_error(uniform_ratio_cdf(r, n, .25))}
    result['ladder_size_jitter'] = ladder
    return result


def _positive_fits(values):
    values = np.asarray(values)
    output = {'n': len(values), 'mean': float(values.mean()),
              'cv': float(values.std() / values.mean()),
              'lag1_correlation': float(np.corrcoef(values[:-1], values[1:])[0, 1])}
    models = {}
    for name, distribution in [('exponential', stats.expon), ('gamma', stats.gamma),
                               ('weibull', stats.weibull_min), ('lognormal', stats.lognorm)]:
        parameters = distribution.fit(values, floc=0)
        ll = float(distribution.logpdf(values, *parameters).sum())
        models[name] = {'parameters_scipy_shape_loc_scale': list(map(float, parameters)),
                        'cdf_error': float(stats.kstest(values, distribution.cdf, args=parameters).statistic),
                        'log_likelihood_per_gap': ll / len(values),
                        'aic': 2 * (len(parameters) - 1) - 2 * ll}
    output['fits'] = models
    return output


def quiet_windows(x):
    counts = np.histogram(x.Time, np.arange(0, 6000.1, .1))[0]
    low = uniform_filter1d(counts.astype(float), 5) / .1 < 100
    low = binary_closing(low, structure=np.ones(4))
    changes = np.diff(np.r_[False, low, False].astype(int))
    starts = np.flatnonzero(changes == 1) * .1
    ends = np.flatnonzero(changes == -1) * .1
    keep = ends - starts > .7
    starts, ends = starts[keep], ends[keep]
    g_times = x.loc[x.Lifespan.eq('G'), 'Time'].to_numpy()
    refined = []
    for start, end in zip(starts, ends):
        points = []
        for left, right, rate_before, rate_after in [(start-.5, start+.5, 180, 54),
                                                     (end-.3, end+.7, 54, 180)]:
            local = g_times[(g_times > left) & (g_times < right)]
            candidates = (np.r_[left, local] + np.r_[local, right]) / 2
            before = np.searchsorted(local, candidates)
            score = (before*np.log(rate_before) + (len(local)-before)*np.log(rate_after)
                     - rate_before*(candidates-left) - rate_after*(right-candidates))
            points.append(float(candidates[np.argmax(score)]))
        refined.append(points)
    return starts, ends, np.array(refined)


def _clock_windows(event_times, starts, durations, rate):
    cumulative = np.r_[0, np.cumsum(durations)]
    times = np.concatenate([event_times[(event_times >= start) & (event_times < start+duration)]
                            - start + cumulative[j]
                            for j, (start, duration) in enumerate(zip(starts, durations))])
    output = _positive_fits(np.diff(times))
    output.update(events=len(times), exposure_seconds=float(sum(durations)),
                  event_rate=float(len(times) / sum(durations)), candidate_rate=rate,
                  candidate_cdf_error=float(stats.kstest(np.diff(times), 'expon', args=(0, 1/rate)).statistic))
    return output


def _pulse_fit(times, ends):
    edges = np.arange(-1, 8.00001, .1)
    counts = sum(np.histogram(times-end, edges)[0] for end in ends)
    output = {}
    for family in ['triangle', 'exponential', 'rectangle']:
        def expected(parameters):
            baseline, amplitude, duration, delay = parameters
            z = np.maximum(edges-delay, 0)
            if family == 'triangle':
                z = np.minimum(z, duration)
                integral = z-z*z/(2*duration)
            elif family == 'exponential':
                integral = duration*(1-np.exp(-z/duration))
            else:
                integral = np.minimum(z, duration)
            return len(ends)*(baseline*np.diff(edges) + amplitude*np.diff(integral))
        def loss(parameters):
            means = expected(parameters)
            return float(np.sum(means-counts*np.log(means)+gammaln(counts+1)))
        fit = minimize(loss, [9.5, 45, 1 if family == 'exponential' else 3, .1],
                       bounds=[(1, 30), (0, 200), (.05, 10), (-.3, 1)],
                       method='Nelder-Mead', options={'maxiter': 3000})
        if not fit.success:
            raise RuntimeError(f'Pulse fit failed: {fit.message}')
        output[family] = {'baseline_amplitude_duration_delay': list(map(float, fit.x)),
                          'poisson_binned_negative_log_likelihood': float(fit.fun),
                          'aic': float(8+2*fit.fun)}
    return output




def background_limit_clock(x, size_median, size_log_sigma):
    """Infer the unthinned clock from q>=600, outside detected quiet windows."""
    starts, ends, _ = quiet_windows(x)
    # Margins remove uncertain transition locations; quantities use the fitted mark law.
    allowed_starts = np.r_[0, ends+.5]
    allowed_ends = np.r_[starts-.3, 6000]
    times = x.loc[x.Lifespan.eq('G') & x.Volume.ge(600), 'Time'].to_numpy()
    probability = float(1-ndtr((np.log(599.5)-np.log(size_median))/size_log_sigma))
    result = {}
    for label, low, high in [('all', 0, 6000), ('first', 0, 3000), ('second', 3000, 6000)]:
        a = np.maximum(allowed_starts, low)
        b = np.minimum(allowed_ends, high)
        keep = b > a
        output = _clock_windows(times, a[keep], b[keep]-a[keep], 180*probability)
        output['fitted_mark_tail_probability'] = probability
        output['implied_background_rate'] = output['event_rate']/probability
        result[label] = output
    return result


def arrival_statistics(x):
    starts, ends, refined = quiet_windows(x)
    is_ioc = x.Lifespan.eq('F').to_numpy()
    ordinary = x.loc[is_ioc & ~x.meta].copy()
    ordinary['block'] = (ordinary.Time // 10).astype(int)
    groups = ordinary.groupby('block')
    blocks = groups.agg(count=('Time', 'size'), far=('touchdist', lambda values: (values >= 2).mean()))
    allowed = np.ones(600, dtype=bool)
    for start, end in zip(starts, ends):
        allowed &= ~((np.arange(600)*10 < end+10) & ((np.arange(600)+1)*10 > start-1))
    clocks = {}
    for name, mask, rate in [('calm', (blocks.far < .3) & allowed, 8),
                              ('turbulent', (blocks.far > .6) & allowed, 12)]:
        ids = blocks.index[mask].to_numpy()
        summary = _clock_windows(ordinary.Time.to_numpy(), ids*10, np.full(len(ids), 10), rate)
        summary['ten_second_count_fano'] = float(blocks.loc[ids, 'count'].var()/blocks.loc[ids, 'count'].mean())
        summary['halves'] = {}
        for label, selected in [('first', ids[ids < 300]), ('second', ids[ids >= 300])]:
            summary['halves'][label] = _clock_windows(ordinary.Time.to_numpy(), selected*10,
                                                     np.full(len(selected), 10), rate)
        clocks[name] = summary
    quiet = _clock_windows(x.loc[~is_ioc, 'Time'].to_numpy(), starts+.3,
                           np.full(len(starts), 2.1), 54)
    quiet['halves'] = {}
    for label, selected in [('first', starts[starts < 3000]), ('second', starts[starts >= 3000])]:
        quiet['halves'][label] = _clock_windows(x.loc[~is_ioc, 'Time'].to_numpy(), selected+.3,
                                               np.full(len(selected), 2.1), 54)
    runs = [c for c in find_chains(x.us.to_numpy(), x.Side.to_numpy(),
                                  is_ioc & x.Volume.eq(160), 500_000) if len(c) >= 3]
    run_starts = x.Time.iloc[[c[0] for c in runs]].to_numpy()
    run_ends = x.Time.iloc[[c[-1] for c in runs]].to_numpy()
    lengths = np.array(list(map(len, runs)))
    values, counts = np.unique(lengths, return_counts=True)
    empirical = counts.cumsum()/counts.sum()
    length_fits = {}
    for low in [20, 21]:
        upper = stats.randint.cdf(values, low, 61)
        lower = stats.randint.cdf(values-1, low, 61)
        length_fits[f'uniform_{low}_through_60'] = {
            'cdf_error': float(max(abs(empirical-upper).max(), abs(empirical-counts/counts.sum()-lower).max())),
            'log_likelihood_per_episode': float(stats.randint.logpmf(lengths, low, 61).mean())}
    mean, sigma = float(lengths.mean()), float(lengths.std())
    for label, upper, lower, logpmf in [
        ('rounded_normal', stats.norm.cdf(values + .5, mean, sigma),
         stats.norm.cdf(values - .5, mean, sigma),
         np.log(stats.norm.cdf(lengths + .5, mean, sigma) - stats.norm.cdf(lengths - .5, mean, sigma))),
        ('geometric', stats.geom.cdf(values, 1 / mean), stats.geom.cdf(values - 1, 1 / mean),
         stats.geom.logpmf(lengths, 1 / mean)),
    ]:
        length_fits[label] = {
            'cdf_error': float(max(abs(empirical-upper).max(), abs(empirical-counts/counts.sum()-lower).max())),
            'log_likelihood_per_episode': float(logpmf.mean())}
    ladder_runs = [c for c in find_chains(x.us.to_numpy(), x.Side.to_numpy(), ~is_ioc,
                                         2_000, x.Price.to_numpy()) if len(c) >= 3]
    waits = run_starts[1:]-run_ends[:-1]
    return {'ordinary_ioc_all_gaps': _positive_fits(np.diff(ordinary.Time)),
            'conditional_ioc_clocks': clocks, 'quiet_G_clock': quiet,
            'quiet_windows': {'count': len(starts), 'coarse_starts': starts.tolist(),
                              'refined_starts': refined[:, 0].tolist(),
                              'refined_ends': refined[:, 1].tolist(),
                              'duration_mean': float(np.diff(refined).mean()),
                              'duration_std': float(np.diff(refined).std()),
                              'start_gaps': _positive_fits(np.diff(refined[:, 0])),
                              'uniform150_300_cdf_error': float(stats.kstest(np.diff(refined[:, 0]), 'uniform', args=(150, 150)).statistic),
                              'gaps_below150': int((np.diff(refined[:, 0]) < 150).sum())},
            'post_quiet_ioc_pulse': _pulse_fit(ordinary.Time.to_numpy(), refined[:, 1]),
            'meta': {'episodes': len(runs), 'buy_episodes': int((x.Side.iloc[[c[0] for c in runs]] == 'B').sum()),
                     'length_mean': float(lengths.mean()), 'length_std': float(lengths.std(ddof=1)),
                     'length_fits': length_fits, 'start_gaps': _positive_fits(np.diff(run_starts)),
                     'end_to_next_start': _positive_fits(waits),
                     'wait_exponential_mean150_cdf_error': float(stats.kstest(waits, 'expon', args=(0, 150)).statistic)},
            'ladder_start_gaps': _positive_fits(np.diff(x.Time.iloc[[c[0] for c in ladder_runs]]))}


def fit_cancel_lifetimes(inserts):
    """Return JSON-ready lifetime fits from a frame with Time/Lifespan/Volume/life.

    Optional touchdist/meta columns enable the same 10-second placement strata
    used in arrival-rate analysis. All scores are continuous log densities in
    seconds, not discrete size likelihoods. Time windows are descriptive checks.
    """
    limits = inserts.loc[inserts.Lifespan.eq('G')]
    observed = limits.loc[limits.life.notna()]
    values = observed.life.to_numpy()
    if not len(values) or np.any(values <= 0):
        raise ValueError('Expected positive observed cancellation lifetimes')

    def score(dist, parameters, sample):
        sample = np.sort(np.asarray(sample))
        n = len(sample)
        cdf = dist.cdf(sample, *parameters)
        return {
            'parameters': [float(p) for p in parameters],
            'ks_cdf_error': float(max(np.max(np.arange(1, n + 1) / n - cdf),
                                      np.max(cdf - np.arange(n) / n))),
            'mean_log_density_seconds_unit': float(dist.logpdf(sample, *parameters).mean()),
        }

    def fit(sample):
        sample = np.asarray(sample)
        return {
            'n': len(sample), 'mean_seconds': float(sample.mean()),
            'median_seconds': float(np.median(sample)), 'max_seconds': float(sample.max()),
            'fits': {dist.name: score(dist, dist.fit(sample, floc=0), sample)
                     for dist in (stats.expon, stats.gamma, stats.lognorm, stats.weibull_min)},
        }

    result = {
        'observed': fit(values),
        'parameter_order': {
            'expon': ['location', 'scale'], 'gamma': ['shape', 'location', 'scale'],
            'lognorm': ['log_std', 'location', 'unrounded_median'],
            'weibull_min': ['shape', 'location', 'scale'],
        },
        'fixed_lognormal_candidates': {
            f'median_{median}_sigma_{sigma}': score(stats.lognorm, (sigma, 0, median), values)
            for median, sigma in ((0.3, 1.0), (0.3, 1.1))
        },
        'quantity_at_most_20': fit(observed.loc[observed.Volume.le(20), 'life']),
    }
    fitted_sigma, _, fitted_median = result['observed']['fits']['lognorm']['parameters']
    result['time_windows'] = {}
    for name, mask in [('first_3000s', observed.Time.lt(3000)),
                       ('3000_to_5940s', observed.Time.ge(3000) & observed.Time.lt(5940))]:
        sample = observed.loc[mask, 'life'].to_numpy()
        result['time_windows'][name] = {
            'n': len(sample),
            'refitted_lognormal': score(stats.lognorm, stats.lognorm.fit(sample, floc=0), sample),
            'full_tape_lognormal': score(stats.lognorm, (fitted_sigma, 0, fitted_median), sample),
        }

    # Reconstruct the recording end from insertion and matched cancellation times.
    end = max(float(inserts.Time.max()), float((observed.Time + observed.life).max()))
    censored_age = (end - limits.loc[limits.life.isna(), 'Time']).to_numpy()
    log_values = np.log(values)
    mean_log, variance_log = float(log_values.mean()), float(log_values.var())

    def censored_loss(parameters):
        mu, sigma = parameters
        return (np.log(sigma) + (variance_log + (mean_log - mu) ** 2) / (2 * sigma ** 2)
                - stats.lognorm.logsf(censored_age, sigma, scale=np.exp(mu)).sum() / len(values))

    censored_fit = minimize(censored_loss, [mean_log, np.sqrt(variance_log)],
                            bounds=[(-10, 10), (0.01, 10)], options={'gtol': 1e-10})
    if not censored_fit.success:
        raise RuntimeError(f'Censored lognormal fit failed: {censored_fit.message}')
    result['terminal_censoring'] = {
        'n': len(censored_age), 'recording_end_seconds': end,
        'max_observed_age_seconds': float(censored_age.max()) if len(censored_age) else 0.0,
        'lognormal_log_mean': float(censored_fit.x[0]),
        'lognormal_log_std': float(censored_fit.x[1]),
        'lognormal_median_seconds': float(np.exp(censored_fit.x[0])),
    }
    result['log_lifetime_lag1_correlation'] = float(np.corrcoef(log_values[:-1], log_values[1:])[0, 1])

    if {'touchdist', 'meta'}.issubset(inserts.columns):
        ordinary_ioc = inserts.loc[inserts.Lifespan.eq('F') & ~inserts.meta]
        far_fraction = ordinary_ioc.touchdist.ge(2).groupby((ordinary_ioc.Time // 10).astype(int)).mean()
        labels = ((observed.Time // 10).astype(int)).map(far_fraction)
        result['placement_strata'] = {
            'definition': '10s bins: ordinary IOC penetration >=2 ticks has fraction <0.1 or >0.6; not verified hidden regimes',
        }
        for name, mask in [('low_penetration', labels.lt(0.1)), ('high_penetration', labels.gt(0.6))]:
            sample = observed.loc[mask & observed.Volume.le(20) & observed.Time.lt(5940), 'life']
            result['placement_strata'][name + '_quantity_at_most_20'] = fit(sample)
    return result


def placement_fit(values, include_ioc_tail=False):
    values = np.asarray(values)
    original_n = len(values)
    finite = values[np.isfinite(values)]
    values = finite[finite >= 0].astype(int)
    q, count = np.unique(values, return_counts=True)
    n = len(values)
    empirical = count.cumsum() / n
    models = {}

    def record(name, parameters, cdf, logpmf):
        error = max(np.max(abs(empirical - cdf(q))),
                    np.max(abs(empirical - count / n - cdf(q - 1))))
        models[name] = {'parameters': parameters, 'cdf_error': float(error),
                        'negative_log_mass_per_order': float(-count @ logpmf(q) / n)}

    p = 1 / (values.mean() + 1)
    record('geometric', {'p': float(p)}, lambda k: stats.geom.cdf(k + 1, p),
           lambda k: stats.geom.logpmf(k + 1, p))
    mean = values.mean()
    record('poisson', {'mean': float(mean)}, lambda k: stats.poisson.cdf(k, mean),
           lambda k: stats.poisson.logpmf(k, mean))

    def exponential_logpmf(k, scale):
        return np.where(k == 0, np.log(-np.expm1(-0.5 / scale)),
                        -(k - 0.5) / scale + np.log(-np.expm1(-1 / scale)))

    fit = optimize.minimize_scalar(
        lambda scale: -count @ exponential_logpmf(q, scale),
        bounds=(0.01, 100), method='bounded')
    if not fit.success:
        raise RuntimeError('Rounded exponential fit failed')
    scale = fit.x
    record('rounded_exponential', {'scale_ticks': float(scale)},
           lambda k: np.where(k < 0, 0, -np.expm1(-(k + 0.5) / scale)),
           lambda k: exponential_logpmf(k, scale))

    p0 = float((values == 0).mean())
    p = float(1 / values[values > 0].mean())
    record('hurdle_geometric', {'p_zero': p0, 'positive_geometric_p': p},
           lambda k: np.where(k < 0, 0, p0 + (1 - p0) * stats.geom.cdf(k, p)),
           lambda k: np.where(k == 0, np.log(p0),
                              np.log1p(-p0) + stats.geom.logpmf(k, p)))
    if include_ioc_tail:
        p1 = float((values == 1).mean())
        tail = values[values >= 2]
        p = float(1 / (tail - 1).mean())
        record('atoms_zero_one_geometric_tail',
               {'p_zero': p0, 'p_one': p1, 'tail_p': p, 'tail_n': len(tail)},
               lambda k: np.where(k < 0, 0, np.where(k == 0, p0,
                   p0 + p1 + (1 - p0 - p1) * stats.geom.cdf(k - 1, p))),
               lambda k: np.where(k == 0, np.log(p0), np.where(k == 1, np.log(p1),
                   np.log1p(-p0 - p1) + stats.geom.logpmf(k - 1, p))))
    return {'selected_n': len(finite), 'nonnegative_n': n,
            'negative_excluded_n': int((finite < 0).sum()),
            'missing_excluded_n': int(original_n - len(finite)), 'models': models}


def return_fits(frame):
    valid = frame.mid.notna()
    time = frame.Time.to_numpy()[valid]
    mid = frame.mid.to_numpy()[valid]
    sample = mid[np.searchsorted(time, np.arange(1, 6000), side='right') - 1]
    returns = np.diff(sample)
    q, count = np.unique(returns, return_counts=True)
    empirical = count.cumsum() / len(returns)
    models = {}
    candidates = [
        ('rounded_normal', stats.norm, [returns.mean(), returns.std()], [(-10, 10), (0.05, 50)]),
        ('rounded_laplace', stats.laplace, [np.median(returns), np.mean(abs(returns))],
         [(-10, 10), (0.05, 50)]),
        ('rounded_student_t', stats.t, [2, 0, 1], [(0.1, 100), (-10, 10), (0.05, 50)]),
    ]
    for name, distribution, initial, bounds in candidates:
        def rv(parameters):
            if name == 'rounded_student_t':
                return distribution(parameters[0], loc=parameters[1], scale=parameters[2])
            return distribution(loc=parameters[0], scale=parameters[1])

        def loss(parameters):
            model = rv(parameters)
            # Survival differences avoid cancellation of tiny positive-tail masses.
            mass = np.where(q > model.median(), model.sf(q - .25) - model.sf(q + .25),
                            model.cdf(q + .25) - model.cdf(q - .25))
            return -count @ np.log(np.maximum(mass, 1e-300))

        fit = optimize.minimize(loss, initial, bounds=bounds)
        if not fit.success:
            raise RuntimeError(f'{name} return fit failed: {fit.message}')
        model = rv(fit.x)
        error = max(np.max(abs(empirical - model.cdf(q + .25))),
                    np.max(abs(empirical - count / len(returns) - model.cdf(q - .25))))
        models[name] = {'parameters': fit.x.tolist(), 'cdf_error': float(error),
                        'negative_log_mass_per_return': float(fit.fun / len(returns))}
    return {'n': len(returns), 'zero_fraction': float((returns == 0).mean()),
            'lag1_correlation': float(np.corrcoef(returns[:-1], returns[1:])[0, 1]),
            'models': models}


def price_statistics(frame, quiet_ends=None):
    second = (frame.Time // 1).astype(int)
    grouped = frame.groupby(second).mid
    ranges = second.map(grouped.max() - grouped.min())
    sign = np.where(frame.Side == 'B', 1, -1)
    depth = sign * (np.where(sign == 1, frame.bid, frame.ask) - frame.Price)
    aggressiveness = sign * (frame.Price - np.where(sign == 1, frame.ask, frame.bid))
    selections = {
        'unchanged_midpoint': ranges.eq(0),
        'range_at_most_two_ticks': ranges.le(2),
        'range_above_two_ticks': ranges.gt(2),
        'unchanged_first_half': ranges.eq(0) & frame.Time.lt(3000),
        'unchanged_second_half': ranges.eq(0) & frame.Time.ge(3000),
    }
    result = {'placements': {}, 'one_second_preinsert_quote_proxy_returns': return_fits(frame)}
    for label, selection in selections.items():
        small_g = selection & frame.Lifespan.eq('G') & frame.Volume.le(20)
        normal_f = selection & frame.Lifespan.eq('F') & ~frame.meta
        result['placements'][label] = {
            'small_limit_depth': placement_fit(depth[small_g]),
            'ordinary_ioc_aggressiveness': placement_fit(aggressiveness[normal_f], True),
        }
    if quiet_ends is not None:
        t, mid = frame.Time.to_numpy(), frame.mid.to_numpy()
        jumps = np.array([np.nanmedian(mid[(t >= end + .15) & (t < end + .45)])
                          - np.nanmedian(mid[(t >= end - .4) & (t < end - .1)])
                          for end in quiet_ends])
        models = {}
        for label, distribution in [('normal', stats.norm), ('laplace', stats.laplace),
                                     ('uniform', stats.uniform)]:
            parameters = distribution.fit(jumps)
            cdf = lambda value: distribution.cdf(value, *parameters)
            models[label] = {'parameters': list(map(float, parameters)),
                             'cdf_error': float(stats.kstest(jumps, cdf).statistic),
                             'negative_log_density_per_jump':
                                 float(-distribution.logpdf(jumps, *parameters).mean())}
        result['quiet_end_jump_proxy'] = {'n': len(jumps), 'magnitudes': jumps.tolist(),
            'models': models,
            'normal_zero_sixty_cdf_error': float(stats.kstest(
                jumps, lambda value: stats.norm.cdf(value, loc=0, scale=60)).statistic)}
    return result


def fit_return_law(values, step, family, hurdle=False):
    values = np.asarray(values)
    q, counts = np.unique(values, return_counts=True)
    empirical = counts.cumsum() / len(values)
    zero = float((values == 0).mean())
    distribution = {'normal': stats.norm, 'laplace': stats.laplace, 'student': stats.t}[family]
    initial = [values.mean(), max(values.std(), .1)]
    bounds = [(-10, 10), (.05, 50)]
    if family == 'student':
        initial, bounds = [2, 0, 1], [(0.1, 100), (-10, 10), (.05, 50)]

    def rv(parameters):
        return distribution(parameters[0], loc=parameters[1], scale=parameters[2]) if family == 'student' else distribution(loc=parameters[0], scale=parameters[1])

    def loss(parameters):
        model = rv(parameters)
        mass = np.where(q > model.median(), model.sf(q - step/2) - model.sf(q + step/2),
                        model.cdf(q + step/2) - model.cdf(q - step/2))
        if hurdle:
            base_zero = model.cdf(step/2) - model.cdf(-step/2)
            mass = np.where(q == 0, zero, (1-zero) * mass / (1-base_zero))
        return -counts @ np.log(np.maximum(mass, 1e-300))

    fit = optimize.minimize(loss, initial, bounds=bounds)
    if not fit.success:
        raise RuntimeError(f'{family} return fit failed: {fit.message}')
    model = rv(fit.x)

    def cdf(k):
        base = model.cdf(k + step/2)
        if not hurdle:
            return base
        base_zero = model.cdf(step/2) - model.cdf(-step/2)
        return ((1-zero) * (base - np.where(k >= 0, base_zero, 0)) / (1-base_zero)
                + np.where(k >= 0, zero, 0))

    error = max(np.max(abs(empirical-cdf(q))),
                np.max(abs(empirical-counts/len(values)-cdf(q-step))))
    return {'parameters': fit.x.tolist(), 'zero_mass': zero if hurdle else None,
            'cdf_error': float(error), 'negative_log_mass_per_return': float(fit.fun/len(values))}


def return_supplement(frame, quiet_starts, quiet_ends):
    valid = frame.mid.notna()
    time, mid = frame.Time.to_numpy()[valid], frame.mid.to_numpy()[valid]
    spread = frame.spread.to_numpy()[valid]
    grid = np.arange(1, 6000)
    index = np.searchsorted(time, grid, side='right') - 1
    returns = np.diff(mid[index])
    start_time = grid[:-1]
    ordinary = frame.loc[frame.Lifespan.eq('F') & ~frame.meta].copy()
    blocks = ordinary.assign(block=(ordinary.Time // 10).astype(int)).groupby('block').touchdist.agg(lambda z: (z >= 2).mean())
    allowed = np.ones(600, dtype=bool)
    for start, end in zip(quiet_starts, quiet_ends):
        allowed &= ~((np.arange(600)*10 < end+10) & ((np.arange(600)+1)*10 > start-1))
    result = {'full_zero_hurdle': {
        family: fit_return_law(returns, .5, family, True)
        for family in ('normal', 'laplace', 'student')}}
    for name, selection in [('calm', blocks < .3), ('turbulent', blocks > .6)]:
        ids = blocks.index[selection & allowed]
        mask = np.isin(start_time // 10, ids) & (start_time // 10 == (start_time+1) // 10)
        step = .5
        if name == 'calm':
            mask &= (spread[index[:-1]] == 1) & (spread[index[1:]] == 1)
            step = 1
        values = returns[mask]
        assert np.allclose(values / step, np.round(values / step))
        result[name] = {'n': len(values), 'lattice_step': step,
                        'zero_fraction': float((values == 0).mean()),
                        'models': {family: fit_return_law(values, step, family)
                                   for family in ('normal', 'laplace', 'student')}}
        fixed = stats.laplace(loc=0, scale=1) if name == 'calm' else stats.norm(loc=0, scale=8.5)
        checks = {}
        for label, selected in [('all', mask), ('first_half', mask & (start_time < 3000)),
                                 ('second_half', mask & (start_time >= 3000))]:
            v = returns[selected]
            q, count = np.unique(v, return_counts=True)
            ec = count.cumsum()/len(v)
            error = max(np.max(abs(ec-fixed.cdf(q+step/2))),
                        np.max(abs(ec-count/len(v)-fixed.cdf(q-step/2))))
            checks[label] = {'n': len(v), 'cdf_error': float(error)}
        result[name]['fixed_candidate'] = {
            'name': 'rounded_Laplace(0,1)' if name == 'calm' else 'rounded_Normal(0,8.5)',
            'checks': checks}
    return result


def self_check():
    from scipy.integrate import quad

    # Check the ratio CDF against the order-statistic integral, not the same formula.
    a, b, r, n = .75, 1.25, 1.3, 4
    integral = quad(lambda minimum: n * (min(r * minimum, b) - minimum)**(n - 1)
                    / (b - a)**n, a, b, points=[b / r])[0]
    assert abs(uniform_ratio_cdf(np.array([r]), n, .25)[0] - integral) < 1e-10
    assert abs(ecdf_error(np.array([.1, .4, .4, .8])) - .35) < 1e-12
    # Deterministic quantiles exercise integer rounding, clamping, and the likelihood fit.
    quantiles = (np.arange(10_000) + .5) / 10_000
    values = np.maximum(1, np.rint(stats.lognorm.ppf(quantiles, 1.4, scale=60)))
    fitted = discrete_fit(values)['parameters']
    assert abs(fitted['median'] - 60) < .05 and abs(fitted['sigma'] - 1.4) < .002
    shape = placement_fit(np.array([0, 0, 1, 1, 2, 3]))
    assert shape['nonnegative_n'] == 6 and shape['negative_excluded_n'] == 0


def write_figure(x, result):
    """A standalone diagnostic figure; numerical reference samples are not market tapes."""
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots

    figure = make_subplots(rows=3, cols=2, subplot_titles=[
        'Ordinary IOC size: CDF residual (percentage points)',
        'Passive size tails: conditional CDF residual (percentage points)',
        'Within-ladder max/min quantity ratio', 'Ordinary IOC arrivals after quiet windows',
        'Small limit depth in unchanged-midpoint seconds', 'Observed cancellation lifetimes'])
    for column, mask in [(1, x.Lifespan.eq('F') & ~x.meta),
                         (2, x.Lifespan.eq('G') & (x.Volume.le(20) | x.Volume.ge(600)))]:
        q, counts = np.unique(x.loc[mask, 'Volume'], return_counts=True)
        if column == 1:
            model = stats.lognorm(1.4, scale=60)
            expected = model.cdf(q + .5)
        else:
            fit = result['quantities']['passive_tail_fit']['lognormal']['parameters']
            model = stats.lognorm(fit['sigma'], scale=fit['median'])
            expected = (model.cdf(q + .5) - np.where(q >= 600, model.cdf(599.5) - model.cdf(20.5), 0))
            expected /= model.cdf(20.5) + model.sf(599.5)
        figure.add_trace(go.Scatter(x=q, y=100*(counts.cumsum()/counts.sum()-expected),
                                   mode='lines', name=f'Size residual {column}'), row=1, col=column)
        figure.add_hline(y=0, line_dash='dot', row=1, col=column)
        figure.update_xaxes(type='log', title_text='Quantity', row=1, col=column)
    chains = [c for c in find_chains(x.us.to_numpy(), x.Side.to_numpy(), x.Lifespan.eq('G'),
                                     2000, x.Price.to_numpy()) if len(c) >= 3]
    q = x.Volume.to_numpy()
    ratios = np.sort([q[c].max()/q[c].min() for c in chains])
    weights = pd.Series(list(map(len, chains))).value_counts(normalize=True)
    grid = np.linspace(1, 2, 200)
    figure.add_trace(go.Scatter(x=ratios, y=np.arange(1,len(ratios)+1)/len(ratios),
                               name='Observed ladder ratios'), row=2, col=1)
    figure.add_trace(go.Scatter(x=grid, y=sum(w*uniform_ratio_cdf(grid,int(n),.25) for n,w in weights.items()),
                               name='Uniform ±25% model'), row=2, col=1)
    figure.update_xaxes(range=[1, 1.8], row=2, col=1)
    ends = result['arrivals']['quiet_windows']['refined_ends']
    times = x.loc[x.Lifespan.eq('F') & ~x.meta, 'Time'].to_numpy()
    edges = np.arange(-1, 8.00001, .1)
    centers = (edges[:-1] + edges[1:])/2
    rate = sum(np.histogram(times-end, edges)[0] for end in ends) / (len(ends)*.1)
    figure.add_trace(go.Scatter(x=centers,y=rate,name='Observed IOC rate'), row=2,col=2)
    baseline,amplitude,duration,delay = result['arrivals']['post_quiet_ioc_pulse']['triangle']['baseline_amplitude_duration_delay']
    predicted = baseline + np.where(centers>=delay, amplitude*np.maximum(1-(centers-delay)/duration,0),0)
    figure.add_trace(go.Scatter(x=centers,y=predicted,name='Triangular intensity fit'), row=2,col=2)
    figure.update_xaxes(title_text='Seconds after estimated quiet end',row=2,col=2)
    figure.update_yaxes(title_text='Orders / second',row=2,col=2)
    second = (x.Time//1).astype(int)
    ranges = second.map(x.groupby(second).mid.agg(lambda v:v.max()-v.min()))
    depth = np.where(x.Side.eq('B'),x.bid-x.Price,x.Price-x.ask)
    mask = ranges.eq(0) & x.Lifespan.eq('G') & x.Volume.le(20) & (depth>=0)
    values = depth[mask].astype(int)
    k = np.arange(7)
    p = result['prices']['placements']['unchanged_midpoint']['small_limit_depth']['models']['hurdle_geometric']['parameters']
    observed = np.bincount(values,minlength=7)[:7]/len(values)
    model = np.where(k==0,p['p_zero'],(1-p['p_zero'])*stats.geom.pmf(k,p['positive_geometric_p']))
    figure.add_trace(go.Bar(x=k,y=observed,name='Observed depth mass'),row=3,col=1)
    figure.add_trace(go.Scatter(x=k,y=model,name='Hurdle geometric',mode='lines+markers'),row=3,col=1)
    figure.update_xaxes(title_text='Ticks behind own touch',row=3,col=1)
    lifetimes = np.sort(x.life.dropna().to_numpy())
    indices = np.linspace(0,len(lifetimes)-1,1000).astype(int)
    figure.add_trace(go.Scatter(x=lifetimes[indices],y=1-(indices+.5)/len(lifetimes),name='Observed lifetime survival'),row=3,col=2)
    sigma,loc,scale = result['lifetimes']['observed']['fits']['lognorm']['parameters']
    figure.add_trace(go.Scatter(x=lifetimes[indices],y=stats.lognorm.sf(lifetimes[indices],sigma,loc,scale),name='Pooled lognormal'),row=3,col=2)
    figure.update_xaxes(type='log',title_text='Lifetime (seconds)',row=3,col=2)
    figure.update_yaxes(type='log',row=3,col=2)
    figure.update_layout(template='plotly_white',height=1200,width=1250,
                         title='Round 4 distribution diagnostics — exploratory conditional fits',
                         legend=dict(orientation='h',y=-.12),margin=dict(b=180))
    path = Path(__file__).parent / 'logs/round4-statistics.html'
    path.parent.mkdir(exist_ok=True)
    figure.write_html(path, include_plotlyjs=True)


def main():
    self_check()
    path = Path(__file__).parent / 'data/round4_public.csv'
    tape = pd.read_csv(path)
    x = tape.loc[tape.Operation.eq('Insert')].copy().reset_index(drop=True)
    cancels = tape.loc[tape.Operation.eq('Cancel')].set_index('OrderId').Time
    x['life'] = x.OrderId.map(cancels) - x.Time
    x['us'] = np.rint(x.Time * 1_000_000).astype(np.int64)
    if x.OrderId.duplicated().any() or not np.all(np.diff(x.us) > 0):
        raise ValueError('Expected unique insertion IDs and strictly increasing times')
    x['meta'] = False
    for chain in find_chains(x.us.to_numpy(), x.Side.to_numpy(),
                             x.Lifespan.eq('F') & x.Volume.eq(160), 500_000):
        if len(chain) >= 3:
            x.loc[chain, 'meta'] = True
    probe = ReplayProbe()
    probe.run(path)
    if len(probe.quotes) != len(x):
        raise RuntimeError('Native replay disagrees with insertion count')
    x[['bid', 'ask']] = probe.quotes
    x['mid'] = (x.bid + x.ask) / 2
    x['spread'] = x.ask - x.bid
    x['touchdist'] = np.where(x.Side.eq('B'), x.Price - x.ask, x.bid - x.Price)
    quantities = quantity_statistics(x)
    arrivals = arrival_statistics(x)
    mark = quantities['passive_tail_fit']['lognormal']['parameters']
    arrivals['background_limit_clock'] = background_limit_clock(x, mark['median'], mark['sigma'])
    result = {'quantities': quantities, 'arrivals': arrivals,
              'lifetimes': fit_cancel_lifetimes(x),
              'prices': price_statistics(x, arrivals['quiet_windows']['refined_ends'])}
    starts, ends, _ = quiet_windows(x)
    result['prices']['conditional_returns'] = return_supplement(x, starts, ends)
    write_figure(x, result)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
