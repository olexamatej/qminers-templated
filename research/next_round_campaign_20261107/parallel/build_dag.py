"""Build a planning DAG, not an agent launcher or trading runner."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
BACKLOG = BASE.parent / 'backlog.json'

# Dependencies on *measured artifacts*. Baseline comparison is separated below.
MEASURE = {
    'D01': [], 'D02': ['D01'], 'D03': ['D02'], 'D04': ['D02'],
    'D05': ['D02'], 'D06': ['D02'], 'D07': ['D02'], 'D08': [],
    'S09': ['D02'], 'S10': ['D02'], 'S11': ['D02'], 'S12': ['D02'],
    'S13': ['D02'], 'S14': ['D02'], 'S15': ['D02'],
    'S16': ['D06', 'S09', 'S11', 'S13', 'S14'],
    'T17': ['D01', 'D08'], 'T18': ['D02', 'D08', 'T17'],
    'T19': ['D02', 'D08', 'T17'], 'T20': ['D02', 'D08', 'T17'],
    'T21': ['D02', 'D08', 'T17', 'S09'],
    'T22': ['D02', 'D08', 'T17', 'S11'],
    'T23': ['D02', 'D08', 'T17', 'S13'],
    'T24': ['D02', 'D08', 'T17', 'S14'],
    'R25': ['D02', 'D08', 'T17'], 'R26': ['D02', 'D08', 'T17'],
    'R27': ['D02', 'D08', 'T17'], 'R28': ['D02', 'D08', 'T17'],
    'R29': ['T18'], 'R30': ['T18', 'D06'],
    'R31': ['T21'], 'R32': ['T21', 'T22'],
}
PREPARE = {'T18': ['D08'], **{i: ['T18'] for i in ['T19', 'T20', 'T21', 'T22', 'R25', 'R26', 'R27', 'R28', 'R31']},
           'T23': ['D08'], 'T24': ['D08'], 'R32': ['T21', 'T22']}
# These require measured baselines for a conclusion, not for simultaneous replay.
COMPARE = {'S10': ['S09'], 'S11': ['S09'], 'S15': ['S09'],
           'T18': ['T17'], 'T19': ['T18'], 'T20': ['T18'],
           'T21': ['T18', 'R31'], 'T22': ['T18', 'T21'],
           'T23': ['T17'], 'T24': ['T17', 'T23'],
           **{i: ['T18'] for i in ['R25', 'R26', 'R27', 'R28', 'R31']}}


def build():
    plan = json.loads(BACKLOG.read_text())
    tasks = plan['tasks']
    assert set(MEASURE) == {t['id'] for t in tasks}
    nodes = [dict(id='G00.contract', experiment=None, phase='contract', depends_on=[],
                  owner='coordinator', resource='main_writer', state='planned',
                  produces='Frozen engine/API/environment policy, ownership, registration and data-access contract.')]
    for task in tasks:
        ident = task['id']
        for phase in ['prepare', 'measure', 'evaluate', 'integrate']:
            if phase == 'prepare':
                deps = ['G00.contract'] + [f'{p}.prepare' for p in PREPARE.get(ident, [])]
                resource = 'agent'
            elif phase == 'measure':
                deps = [f'{ident}.prepare'] + [f'{p}.measure' for p in MEASURE[ident]]
                if ident not in ['D01', 'D08']:
                    deps += ['G01.dataset']
                resource = ('replay' if task['tracking'] in ['runner', 'runner_extension_required']
                            else 'analysis' if task['tracking'] in ['external_analysis', 'postprocess'] else 'agent')
            elif phase == 'evaluate':
                deps = [f'{ident}.measure'] + [f'{p}.measure' for p in COMPARE.get(ident, [])]
                resource = 'agent'
            else:
                deps = [f'{ident}.evaluate']
                resource = 'main_writer'
            nodes.append(dict(id=f'{ident}.{phase}', experiment=ident, phase=phase,
                              depends_on=list(dict.fromkeys(deps)), owner='coordinator' if phase == 'integrate' else f'agent:{ident}',
                              resource=resource, state='planned',
                              dependency_condition='terminal' if phase in ['evaluate', 'integrate'] else 'artifact_valid',
                              launchable=ident != 'R25' or phase != 'measure',
                              blocked_by_capability='configurable-engine-latency' if ident == 'R25' and phase == 'measure' else None))
    nodes.append(dict(id='G01.dataset', experiment=None, phase='dataset', depends_on=['D01.measure'],
                      owner='coordinator', resource='main_writer', state='planned',
                      produces='One registered canonical CSV hash, immutable splits and reports/hypotheses for released tasks.'))
    graph = dict(version=1,kind='planning-dag-not-executable-scheduler',
                 tracker_reference_commit=plan['tracker_reference_commit'], dataset=None,
                 tracking_convenience_reference_commit='d2591bd971ecfeeca8c380327a4ee932b3b83e31',
                 experiment_count=32, nodes=nodes,
                 release_policy='Dispatch any ready phase; never wait for a whole layer or all experiments.',
                 registration_policy='Before every measure, coordinator must have committed its report/hypothesis and candidate if applicable; prepare-only does not register or run it.',
                 resources=dict(agent='Use available orchestration slots; one owner per experiment; no fixed three-worker design limit.',
                                replay='Bounded pool, increase only within CPU/RAM/disk limits; no benchmark or speedup claim.',
                                analysis='Bounded pool; manifest-limited train only.',main_writer=1),
                 controls=dict(final_owner='coordinator-only-in-canonical-checkout',worker_final_allowed=False,
                               worker_submission_allowed=False,worker_main_write_allowed=False,
                               validation_unique_configurations=12,external_release_required_for_validation=True,
                               reserved_suffix_access_allowed=False),
                 adaptation='New hypothesis after results creates a new ID/graph revision and forward edges; never mutate ancestors or add a backward edge.',
                 unsupported_measure_nodes=['R25.measure'],
                 terminal_states=['completed', 'failed', 'skipped'],
                 failure_policy='A technical prerequisite failure produces skipped descendants where valid artifacts are required; preserve reasons, then evaluate/archive failed or skipped attempts without inventing run outcomes. A technically valid losing run still satisfies artifact_valid.',
                 notes=['prepare means implementation committed and local targeted verification passed; reusable source may be consumed before economic results.',
                        'Measurements are train only by default; a measured failure is preserved. Only verified successful prerequisites release dependent measurement.',
                        'Every completed attempt, including failed/inconclusive, is eligible for archival integration; final selection is outside this train DAG.',
                        'Registration and integration use a single writer; baseline raw artifacts may be consumed before its prose evaluation/merge.',
                        'This DAG implements no launches, claims, pool, merger, comparison or submissions.'])
    (BASE/'dag.json').write_text(json.dumps(graph,ensure_ascii=False,indent=2)+'\n')
    lines=['flowchart LR', '  %% Measurement dependencies only; phase-complete DAG is in dag.json.', '  G00["Kontrakt a vlastníci"] --> D08', '  G00 --> D01', '  D01 --> G01["Jeden dataset a splity"]']
    labels={t['id']:t['title'] for t in tasks}
    for prefix,title in [('D','Trh a správnost'),('S','Signály'),('T','Strategie'),('R','Odolnost a kontroly')]:
        lines.append(f'  subgraph {prefix}GROUP["{title}"]')
        for t in tasks:
            if t['id'].startswith(prefix): lines.append(f'    {t["id"]}["{t["id"]} · {labels[t["id"]]}"]')
        lines.append('  end')
    for ident,deps in MEASURE.items():
        for dep in deps: lines.append(f'  {dep} --> {ident}')
    lines += ['  G01 --> D02','  G01 --> T17',
              '  T21 --> E21["T21: závěr po kontrole"]',
              '  R31 --> E21',
              '  classDef missing stroke:#b85c00,stroke-width:3px;', '  class R25 missing;']
    (BASE/'measurement.mmd').write_text('\n'.join(lines)+'\n')
    edges = [('G00', 'D08'), ('G00', 'D01'), ('D01', 'G01')]
    edges += [(parent, ident) for ident, parents in MEASURE.items() for parent in parents]
    edges += [('G01', 'D02'), ('G01', 'T17'), ('T21', 'E21'), ('R31', 'E21')]
    visual_nodes = [dict(id='G00', title='Kontrakt a vlastníci'), dict(id='G01', title='Dataset a splity')]
    visual_nodes += [dict(id=t['id'], title=t['title']) for t in tasks]
    visual_nodes += [dict(id='E21', title='Závěr T21 po kontrole')]
    payload = dict(nodes=visual_nodes, edges=edges, tasks=tasks, phases=nodes)
    template = (BASE/'graph.template.html').read_text()
    (BASE/'graph.html').write_text(template.replace('__DATA__', json.dumps(payload, ensure_ascii=False, allow_nan=False).replace('</', '<\\/')))
    return graph


if __name__ == '__main__':
    graph = build()
    print(f'Built {len(graph["nodes"])} phase nodes for {graph["experiment_count"]} experiments; no tasks launched.')
