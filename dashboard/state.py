"""Canonical URL state, validated against server-visible records only."""
from urllib.parse import parse_qs, urlencode
from .market import visible_end

KEYS = ('tab', 'dataset', 'split', 'baseline', 'ref', 'run', 't0_us', 't1_us', 'overlay', 'hypothesis', 'problem')


def encode(state, **changes):
    """Canonical query string; a pinned default baseline is implied by the split, so it is omitted."""
    if state.get('pinned') and 'baseline' not in changes:
        changes['baseline'] = None
    return '?' + urlencode({k: v for k, v in (state | changes).items() if k in KEYS and v is not None and v != ''})


def parse(search, sources, datasets, runs, default_baseline=None):
    warnings = []
    parsed = parse_qs((search or '').lstrip('?'), keep_blank_values=True, max_num_fields=32)
    state = {}
    for key, values in parsed.items():
        if key not in KEYS or len(values) != 1:
            warnings.append(f'Neplatný parametr: {key}')
        elif values[0]:
            state[key] = values[0]
    if state.get('tab') not in ('experimenty', 'trh'):
        if 'tab' in state:
            warnings.append('Neznámá záložka')
        state['tab'] = 'experimenty'
    if state.get('dataset') not in datasets:
        if 'dataset' in state:
            warnings.append('Neznámý dataset')
        state['dataset'] = next(iter(datasets), '')
    dataset = datasets.get(state['dataset'])
    if not dataset:
        return state, warnings
    segments = {s['name']: s for s in dataset['segments']}
    if 'test' in segments and not sources.opening(dataset):
        segments.pop('test')
    if state.get('split') not in segments:
        if 'split' in state:
            warnings.append('Split neexistuje nebo je zamčen')
        state['split'] = next(iter(segments), 'train')
    visible = {r.id: r for r in runs}
    if 'baseline' not in state and default_baseline and not search:
        state['baseline'] = default_baseline
    for key in ('baseline', 'run', 'overlay'):
        if key in state and (state[key] not in visible or visible[state[key]].dataset != dataset['id']):
            warnings.append(f'{key}: běh nebyl nalezen nebo není přístupný')
            state.pop(key)
    if state.get('ref') not in (None, 'off'):
        state.pop('ref')
        warnings.append('Neplatný přepínač baseline')
    if state.get('ref') == 'off':
        state.pop('baseline', None)
    elif 'baseline' not in state:
        # The pinned run is a declared default, not inferred; it stays out of the URL (`pinned` is not a KEY).
        pinned = visible.get(sources.pinned_baselines().get(dataset['id'], {}).get(state['split']))
        if pinned and pinned.dataset == dataset['id'] and pinned.split == state['split'] and pinned.status == 'completed':
            state['baseline'], state['pinned'] = pinned.id, True
    if 'overlay' in state and visible[state['overlay']].status != 'completed':
        state.pop('overlay')
        warnings.append('Overlay vyžaduje dokončený běh')
    low, high = dataset['first_us'], visible_end(sources, dataset)
    if state['tab'] == 'experimenty':
        segment = segments[state['split']]
        low, high = segment['start_us'], min(segment['end_us'], high)
    if ('t0_us' in state) != ('t1_us' in state):
        state.pop('t0_us', None)
        state.pop('t1_us', None)
        warnings.append('Řez vyžaduje obě hranice')
    if 't0_us' in state:
        try:
            start, end = int(state['t0_us']), int(state['t1_us'])
            if start >= end:
                raise ValueError()
            clipped = max(low, start), min(high, end)
            if clipped[0] >= clipped[1]:
                raise ValueError()
            if clipped != (start, end):
                warnings.append(f'Řez omezen na {state["split"] if state["tab"] == "experimenty" else "přístupnou pásku"}')
            state['t0_us'], state['t1_us'] = clipped
        except (ValueError, OverflowError):
            state.pop('t0_us', None)
            state.pop('t1_us', None)
            warnings.append('Neplatný časový řez')
    if state.get('problem') not in (None, 'failed', 'unfinished', 'corrupt_or_incomplete', 'logs'):
        state.pop('problem')
        warnings.append('Neplatný filtr problémů')
    return state, warnings


def bounds(state, dataset, sources):
    segment = next(s for s in dataset['segments'] if s['name'] == state['split'])
    low, high = (segment['start_us'], segment['end_us']) if state['tab'] == 'experimenty' else (dataset['first_us'], visible_end(sources, dataset))
    return int(state.get('t0_us', low)), int(state.get('t1_us', high))
