"""Audit saved train-only evidence; does not run a strategy or contact a server."""
import ast
import copy
import hashlib
import json
from pathlib import Path
import statistics
import subprocess

HERE = Path(__file__).resolve().parent
RESULTS = HERE / 'results'
LEAD = Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first')
RUNS = {
    'tsl0': '856547763c07',
    'noimp': '54d732f88709',
    'noflip': 'f76ae8ee306f',
    'k1': '9384d1d9921f',
}


def read(name, mode='wf', ks=range(1, 6)):
    return [json.loads((RESULTS / f'{name}__{mode}{k}.json').read_text()) for k in ks]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    # Resolve full immutable IDs from their unique supplied suffixes.
    ids = {}
    for label, supplied in RUNS.items():
        suffix = supplied.split('-')[-1]
        found = list((LEAD / 'experiments/runs').glob(f'*-{suffix}'))
        assert len(found) == 1, (label, found)
        ids[label] = found[0].name
    rows = []
    for label, run in ids.items():
        original = json.loads((LEAD / 'experiments/runs' / run / 'outcome.json').read_text())
        for saved, fold in zip(read(label), original['folds'], strict=True):
            assert round(saved['pnl'], 2) == round(fold['metrics']['pnl'], 2), (label, saved['k'])
            rows.append([label, 'wf', saved['k'], round(saved['pnl'], 2)])
    for label, suffix in (('tsl0', 'd80db8b68069'), ('k1', 'b9b484338227')):
        paths = list((LEAD / 'experiments/runs').glob(f'*-{suffix}'))
        assert len(paths) == 1
        original = json.loads((paths[0] / 'outcome.json').read_text())
        for saved, fold in zip(read(label, 'pk', (1, 2)), original['folds'][:2], strict=True):
            assert round(saved['pnl'], 2) == round(fold['metrics']['pnl'], 2)
            rows.append([label, 'pk', saved['k'], round(saved['pnl'], 2)])

    source = (HERE / 'k1p.py').read_bytes()
    parent_path = 'experiments/r2-20261107-193000z-information-first/variants/tsl0_noimp_noflip.py'
    parent = subprocess.check_output(['git', 'show', f'15334b52:{parent_path}'], cwd=HERE)
    tree = ast.parse(source)
    clean = copy.deepcopy(tree)
    clean.body = [n for n in clean.body if not (isinstance(n, ast.FunctionDef) and n.name == '_u01')
                  and not (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == '_M64'
                                                           for t in n.targets))]
    for cls in (n for n in clean.body if isinstance(n, ast.ClassDef)):
        cls.body = [n for n in cls.body if not (isinstance(n, ast.Assign)
                    and any(isinstance(t, ast.Name) and t.id.startswith('PL_') for t in n.targets))]
        for fn in (n for n in cls.body if isinstance(n, ast.FunctionDef)):
            fn.body = [n for n in fn.body if not (
                isinstance(n, ast.Assign) and any(isinstance(t, ast.Attribute) and t.attr.startswith('pl_')
                                                 for t in n.targets)) and not (
                isinstance(n, ast.If) and ast.unparse(n.test) == 'self.PL_P2 or self.PL_PV')]
    assert ast.dump(clean) == ast.dump(ast.parse(parent)), 'Non-placebo source drift'
    helper = ast.Module(body=[n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name == '_u01')
                             or (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == '_M64'
                                                                  for t in n.targets))], type_ignores=[])
    namespace = {}
    exec(compile(helper, 'saved-randomization', 'exec'), namespace)
    uniform = namespace['_u01']
    masks = {}
    for salt in (0x51A2, 0x7E3B):
        signatures = []
        for seed in range(1, 11):
            values = [uniform(block, seed, salt) for block in range(3600)]
            assert all(0 <= v < 1 for v in values)
            mask = bytes(v < .5 for v in values)
            signatures.append(sha(mask))
            assert values == [uniform(block, seed, salt) for block in range(3600)]
        assert len(set(signatures)) == 10, 'Seed ignored by randomization'
        masks[str(salt)] = signatures
    assert masks[str(0x51A2)] != masks[str(0x7E3B)]

    for p in RESULTS.glob('*__*.json'):
        r = json.loads(p.read_text())
        assert 67 <= r['window'][0] < r['window'][1] <= 3_600_000_000, p
        assert r['engine_final_us'] <= 3_600_000_000, p
    verdicts = json.loads((RESULTS / 'verdicts.json').read_text())
    seed_evidence = {}
    for label, prefix in (('joint', 'pj'), ('imp', 'pi'), ('flip', 'pf')):
        arrays = [read(f'{prefix}_s{seed}') for seed in range(1, 11)]
        for seed, rs in enumerate(arrays, 1):
            assert all(r['params']['PL_SEED'] == seed for r in rs)
        unique = len({tuple(r['pnl'] for r in rs) for rs in arrays})
        assert unique == 10
        v = verdicts[f'{label}_wf_12345']
        assert v['n_seeds'] == 10
        base = read('tsl0')
        deltas = [sum(r['pnl'] - b['pnl'] for r, b in zip(rs, base, strict=True)) for rs in arrays]
        assert round(statistics.median(deltas), 2) == v['median']
        assert [round(x, 2) for x in deltas] == v['placebo_deltas']
        seed_evidence[label] = {'n': 10, 'unique_pnl_fingerprints': unique}
    jobs = json.loads((HERE / 'jobs_a1cal.json').read_text())
    complete = [j for j in jobs if (RESULTS / f'{j[0]}__{j[2]}{j[3]}.json').exists()]
    provenance = {name: sha((HERE / name).read_bytes()) for name in ('run.py', 'k1p.py', 'batch.py',
                                                                'PREREG.md', 'AMENDMENT_A1.md')}
    provenance['original_k1_at_15334b52'] = sha(parent)
    result = {
        'attribution': {'member': 'Dominik Huml', 'model': 'gpt-6.1-sol', 'effort': 'high'},
        'reference_pnl_equal': rows, 'reference_comparisons': len(rows),
        'placebo_off_ast_equals_parent': True, 'source_sha256': provenance,
        'randomization_masks_sha256': masks, 'seed_evidence': seed_evidence,
        'a1_calibration_completed': len(complete), 'a1_calibration_planned': len(jobs),
        'a1_test_seed_21_30_records': len(list(RESULTS.glob('a1t*__*.json'))),
        'a1_status': 'INCOMPLETE; dispatcher stopped by instruction; no new local runs',
        'limitations': ['Matching is aggregate across folds, not per fold/state cell.',
                        'Order kind records placement relative to touch at submission, not at fill.',
                        'Markout horizons clip at the fold end.',
                        'Joint original WF matching invalid; secondary nominal verdicts are descriptive.',
                        'PK blocks 1-2 were used in candidate selection; not independent discovery holdout.'],
    }
    (RESULTS / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'reference_comparisons': len(rows), 'source_equivalence': True,
                      'seed_evidence': seed_evidence, 'a1_complete': len(complete), 'status': 'PASS audit'}))


if __name__ == '__main__':
    main()
