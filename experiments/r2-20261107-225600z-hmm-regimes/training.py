"""Prefix-only diagonal Gaussian HMM fitting for CONTRACT.md v1."""
import ast
import copy
import hashlib
import json

import numpy as np

CUTOFF_US = 1_350_000_000
WARMUP_US = 60_000_000
HORIZON_US = 500_000
SEED = 611
VAR_FLOOR = 0.001
BASELINE_SHA = '03a46317e4158b23f84b2a0737db89d08252359d8e38191bdf4463c9ea6b0b0c'
CACHE_SHA = '23aaeb5a916f77ab46062097fe95005b8886b88ec61f684ad71856806257f6e3'
FIT_SPECS = [('full', 3, [0, 1, 2, 3, 4, 5]),
             ('a01_one_state', 1, [0, 1, 2, 3, 4, 5]),
             ('a08_no_price', 3, [3, 4, 5]),
             ('a09_no_flow_depth', 3, [0, 1, 2, 3]),
             ('a10_two_states', 2, [0, 1, 2, 3, 4, 5])]


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def baseline_constants(source):
    tree = ast.parse(source)
    values = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in ('COEF', 'INTERCEPT', 'PRED_CLIP', 'COEF_T'):
                    values[target.id] = ast.literal_eval(node.value)
    if len(values['COEF']) != 15 or values['COEF_T'] is not None:
        raise ValueError('Expected original 15-feature baseline with COEF_T=None')
    return values


def feature_ast(source):
    node = next(n for n in ast.walk(ast.parse(source))
                if isinstance(n, ast.FunctionDef) and n.name == '_features')
    return ast.dump(node, include_attributes=False)


def raw_emissions(rec):
    x = rec[:, 5:20]
    return np.column_stack((np.log1p(np.abs(x[:, 10:13])),
                            np.log1p(rec[:, 2]), np.abs(x[:, 8]),
                            np.log1p(rec[:, 3] + rec[:, 4])))


def prepare_data(rec, mids, constants):
    # Discard suffix before validation, standardization, label lookup or fitting.
    rec = np.asarray(rec, dtype=float)
    mids = np.asarray(mids, dtype=float)
    rec = rec[(rec[:, 0] >= 67) & (rec[:, 0] < CUTOFF_US)]
    mids = mids[(mids[:, 0] >= 67) & (mids[:, 0] < CUTOFF_US)]
    if len(rec) == 0 or len(mids) == 0 or not np.isfinite(rec).all() or not np.isfinite(mids).all():
        raise ValueError('Missing or nonfinite prefix')
    if np.any(np.diff(rec[:, 0]) <= 0) or np.any(np.diff(mids[:, 0]) < 0):
        raise ValueError('Prefix must be chronological')
    fit_mask = rec[:, 0] >= WARMUP_US
    if not fit_mask.any():
        raise ValueError('No post-warmup fit observations')
    raw = raw_emissions(rec)
    if not np.isfinite(raw).all():
        raise ValueError('Invalid emission inputs')
    center = raw[fit_mask].mean(axis=0)
    scale = np.maximum(raw[fit_mask].std(axis=0), 1e-6)
    z = np.clip((raw - center) / scale, -8, 8)
    end = rec[:, 0] + HORIZON_US
    label_mask = fit_mask & (end < CUTOFF_US) & (end < mids[-1, 0])
    indices = np.searchsorted(mids[:, 0], end, side='right') - 1
    label_mask &= indices >= 0
    labels = mids[np.maximum(indices[label_mask], 0), 1] - rec[label_mask, 1]
    # Preserve baseline addition order instead of using a potentially reordered BLAS dot.
    pred = np.full(len(rec), constants['INTERCEPT'], dtype=float)
    for c, column in zip(constants['COEF'], rec[:, 5:20].T):
        pred += c * column
    pred = np.clip(pred, -constants['PRED_CLIP'], constants['PRED_CLIP'])
    return dict(z=z, center=center, scale=scale, fit_mask=fit_mask,
                label_mask=label_mask, labels=labels, pred=pred, times=rec[:, 0],
                label_ends=end[label_mask], last_mid_change_us=float(mids[-1, 0]))


def emission_logprob(x, means, variances):
    return -0.5 * (np.log(2 * np.pi * variances)[None, :, :] +
                   (x[:, None, :] - means[None, :, :]) ** 2 / variances[None, :, :]).sum(axis=2)


def forward_filter(x, means, variances, transition, prior, iid=False, occupancy=None):
    logp = emission_logprob(np.asarray(x), np.asarray(means), np.asarray(variances))
    shift = logp.max(axis=1)
    emissions = np.exp(np.maximum(logp - shift[:, None], -700))
    alpha = np.empty_like(emissions)
    scales = np.empty(len(x))
    for t in range(len(x)):
        p = prior if t == 0 else (occupancy if iid else alpha[t - 1] @ transition)
        row = p * emissions[t]
        scales[t] = row.sum()
        alpha[t] = row / scales[t]
    return alpha, float(np.sum(np.log(scales) + shift)), emissions, scales


def expectation(x, means, variances, transition, prior):
    alpha, ll, emissions, scales = forward_filter(x, means, variances, transition, prior)
    beta = np.ones_like(alpha)
    counts = np.zeros_like(transition)
    for t in range(len(x) - 2, -1, -1):
        future = emissions[t + 1] * beta[t + 1] / scales[t + 1]
        beta[t] = transition @ future
        counts += alpha[t, :, None] * transition * future[None, :]
    gamma = alpha * beta
    gamma /= gamma.sum(axis=1, keepdims=True)
    return gamma, counts, ll


def initialize(x, k, seed):
    rng = np.random.default_rng(seed)
    centers = [x[rng.integers(len(x))].copy()]
    for _ in range(1, k):
        distance = ((x[:, None, :] - np.asarray(centers)) ** 2).sum(axis=2).min(axis=1)
        index = int(rng.choice(len(x), p=distance / distance.sum())) if distance.sum() else 0
        centers.append(x[index].copy())
    centers = np.asarray(centers)
    for _ in range(20):
        labels = ((x[:, None, :] - centers) ** 2).sum(axis=2).argmin(axis=1)
        for state in range(k):
            if np.any(labels == state):
                centers[state] = x[labels == state].mean(axis=0)
    variances = np.tile(np.maximum(x.var(axis=0), VAR_FLOOR), (k, 1))
    for state in range(k):
        if np.any(labels == state):
            variances[state] = np.maximum(x[labels == state].var(axis=0), VAR_FLOOR)
    return centers, variances


def fit_hmm(x, k, seed=SEED, max_iter=30, tol=1e-6):
    x = np.asarray(x, dtype=float)
    if x.ndim != 2 or len(x) < k or not np.isfinite(x).all():
        raise ValueError('Expected finite observations, at least K rows')
    means, variances = initialize(x, k, seed)
    pseudocount = np.ones((k, k)) + np.eye(k) * 9
    transition = pseudocount / pseudocount.sum(axis=1, keepdims=True)
    prior = np.full(k, 1 / k)
    history = []
    warnings = []
    for iteration in range(max_iter):
        gamma, counts, ll = expectation(x, means, variances, transition, prior)
        history.append(ll)
        if iteration and abs(history[-1] - history[-2]) / len(x) < tol:
            break
        mass = gamma.sum(axis=0)
        for state in range(k):
            if mass[state] < 1e-8:
                warnings.append(f'iteration {iteration}: state {state} empty; retained emission')
                continue
            means[state] = (gamma[:, state, None] * x).sum(axis=0) / mass[state]
            variances[state] = np.maximum((gamma[:, state, None] * (x - means[state]) ** 2).sum(axis=0) / mass[state], VAR_FLOOR)
        transition = counts + pseudocount
        transition /= transition.sum(axis=1, keepdims=True)
    gamma, _, final_ll = expectation(x, means, variances, transition, prior)
    if final_ll != history[-1]:
        history.append(final_ll)
    occupancy = gamma.mean(axis=0)
    for state, mass in enumerate(gamma.sum(axis=0)):
        if mass < 200:
            warnings.append(f'final state {state} effective mass {mass:.6f} below 200')
    if np.any(np.diff(history) < -1e-6):
        warnings.append('Unpenalized loglikelihood decreased; EM uses transition pseudocount prior')
    return dict(means=means, vars=variances, transition=transition, prior=prior,
                occupancy=occupancy), dict(loglikelihood=history, iterations=iteration + 1,
                effective_mass=gamma.sum(axis=0).tolist(), warnings=warnings)


def calibrate(pred, labels, weights, constraint=None):
    a = np.zeros(weights.shape[1])
    b = np.ones(weights.shape[1])
    mass = weights.sum(axis=0)
    for state, total in enumerate(mass):
        if total < 200:
            continue
        w = weights[:, state] / total
        ep, ep2 = w @ pred, w @ (pred * pred)
        ey, epy = w @ labels, w @ (pred * labels)
        if constraint == 'no_intercept':
            b[state] = (epy + .01) / (ep2 + .01)
        elif constraint == 'no_gain':
            a[state] = (ey - ep) / 1.01
        else:
            a[state], b[state] = np.linalg.solve([[1.01, ep], [ep, ep2 + .01]], [ey, epy + .01])
    return np.clip(a, -.5, .5), np.clip(b, 0, 2), mass


def fit_variant(task):
    name, k, dims, data = task
    fitted, evidence = fit_hmm(data['z'][data['fit_mask']][:, dims], k)
    model = dict(n_states=k, dims=dims, center=data['center'], scale=data['scale'],
                 **fitted, iid=False, hard=False, passive=True, takes=True)
    return name, model, evidence


def finish_models(fits, data):
    models = {name: model for name, model, _ in fits}
    evidence = {name: record for name, _, record in fits}
    for name in ('a02_iid', 'a03_hard', 'a04_no_intercept', 'a05_no_gain', 'a06_passive_only', 'a07_takes_only'):
        models[name] = copy.deepcopy(models['full'])
    models['a02_iid']['iid'] = True
    models['a03_hard']['hard'] = True
    models['a06_passive_only']['takes'] = False
    models['a07_takes_only']['passive'] = False
    for name, model in models.items():
        weights = forward_filter(data['z'][:, model['dims']], model['means'], model['vars'],
                                 model['transition'], model['prior'], model['iid'], model['occupancy'])[0]
        if model['hard']:
            weights = np.eye(model['n_states'])[weights.argmax(axis=1)]
        constraint = {'a04_no_intercept': 'no_intercept', 'a05_no_gain': 'no_gain'}.get(name)
        a, b, mass = calibrate(data['pred'][data['label_mask']], data['labels'], weights[data['label_mask']], constraint)
        model.update(calibration_a=a, calibration_b=b)
        evidence.setdefault(name, {'emissions_reused_from': 'full'})
        evidence[name]['calibration_mass'] = mass.tolist()
        evidence[name]['calibration_fallback_states'] = np.flatnonzero(mass < 200).tolist()
    models = json.loads(json.dumps(models, default=lambda a: a.tolist(), allow_nan=False))
    return dict(sorted(models.items())), evidence
