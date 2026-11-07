"""Check planning artifacts; this neither dispatches agents nor runs strategies."""
import copy
import json
from pathlib import Path
import re

BASE = Path(__file__).resolve().parent


def topology(nodes):
    by_id = {n['id']: n for n in nodes}
    if len(by_id) != len(nodes):
        raise ValueError('Duplicate node ID')
    levels = {}
    todo = set(by_id)
    while todo:
        ready = sorted(i for i in todo if set(by_id[i]['depends_on']) <= levels.keys())
        if not ready:
            raise ValueError('Cycle or unknown prerequisite: ' + ', '.join(sorted(todo)))
        for i in ready:
            levels[i] = 1 + max((levels[p] for p in by_id[i]['depends_on']), default=-1)
        todo.difference_update(ready)
    return by_id, levels


def width(by_id, levels):
    # Exact DAG width via minimum chain cover and bipartite matching of reachability.
    reach = {}
    for i in sorted(by_id, key=levels.get, reverse=True):
        children = {j for j in by_id if i in by_id[j]['depends_on']}
        reach[i] = children | set().union(*(reach[j] for j in children)) if children else set()
    matched = {}

    def augment(i, seen):
        for j in sorted(reach[i]):
            if j in seen:
                continue
            seen.add(j)
            if j not in matched or augment(matched[j], seen):
                matched[j] = i
                return True
        return False

    for i in by_id:
        augment(i, set())
    return len(by_id) - len(matched)


def main():
    graph = json.loads((BASE / 'dag.json').read_text())
    tasks = json.loads((BASE.parent / 'backlog.json').read_text())['tasks']
    ids = {t['id'] for t in tasks}
    by_id, levels = topology(graph['nodes'])
    assert len(ids) == 32 and len(by_id) == 130
    assert graph['kind'] == 'planning-dag-not-executable-scheduler'
    assert graph['controls']['validation_unique_configurations'] == 12
    assert graph['controls']['worker_final_allowed'] is False
    assert graph['controls']['worker_submission_allowed'] is False
    assert graph['resources']['main_writer'] == 1
    for i in ids:
        for phase in ['prepare', 'measure', 'evaluate', 'integrate']:
            node = by_id[f'{i}.{phase}']
            assert node['state'] == 'planned'
            expected = 'terminal' if phase in ['evaluate', 'integrate'] else 'artifact_valid'
            assert node['dependency_condition'] == expected
        assert f'{i}.prepare' in by_id[f'{i}.measure']['depends_on']
        assert f'{i}.measure' in by_id[f'{i}.evaluate']['depends_on']
        assert by_id[f'{i}.integrate']['depends_on'] == [f'{i}.evaluate']
        assert by_id[f'{i}.integrate']['owner'] == 'coordinator'
        if i not in ['D01', 'D08']:
            assert 'G01.dataset' in by_id[f'{i}.measure']['depends_on']
    assert not by_id['R25.measure']['launchable']
    assert by_id['R25.measure']['blocked_by_capability'] == 'configurable-engine-latency'
    assert 'T21.measure' in by_id['R31.measure']['depends_on']
    assert 'R31.measure' in by_id['T21.evaluate']['depends_on']
    assert 'T21.evaluate' not in by_id['R31.measure']['depends_on']
    assert 'T18.measure' not in by_id['T19.measure']['depends_on']
    assert 'T18.measure' in by_id['T19.evaluate']['depends_on']
    print(f'PASS phase DAG: {len(by_id)} nodes, {sum(len(n["depends_on"]) for n in by_id.values())} edges; no cycles or unknown prerequisites.')
    print('PASS phase chains, technical-artifact versus terminal gates, archival ownership, blocked latency, validation/final policy.')
    prepared = [i for i, n in by_id.items() if n['phase'] == 'prepare' and n['depends_on'] == ['G00.contract']]
    print(f'Graph property: {len(prepared)} preparation nodes ready immediately after G00; exact dependency width {width(by_id, levels)}; longest chain {max(levels.values()) + 1} nodes.')
    print('Width ignores agent/CPU/disk/single-writer limits; not a runtime or speedup measurement.')

    text = (BASE / 'measurement.mmd').read_text()
    edges = re.findall(r'^\s*(\w+)(?:\[[^\n]*?\])?\s*-->\s*(\w+)', text, re.M)
    names = {i for edge in edges for i in edge}
    diagram = [dict(id=i, depends_on=[a for a, b in edges if b == i]) for i in names]
    topology(diagram)
    assert ids <= names
    print(f'PASS Mermaid graph: {len(names)} nodes, {len(edges)} edges; no cycles, all 32 experiments present.')

    for mutation in ['cycle', 'missing', 'duplicate']:
        altered = copy.deepcopy(graph['nodes'])
        if mutation == 'cycle':
            next(n for n in altered if n['id'] == 'T21.measure')['depends_on'].append('R31.measure')
        elif mutation == 'missing':
            altered[1]['depends_on'].append('nonexistent')
        else:
            altered.append(copy.deepcopy(altered[0]))
        try:
            topology(altered)
        except ValueError:
            continue
        raise AssertionError('Verifier missed mutation: ' + mutation)
    print('PASS verifier sensitivity: deliberate cycle, missing prerequisite and duplicate ID all rejected.')
    print('NOT RUN: scheduler, process concurrency, strategies, live agent-per-experiment dispatch or submissions.')


if __name__ == '__main__':
    main()
