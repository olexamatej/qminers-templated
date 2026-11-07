"""Guard: strategy_r2vol.py must keep _features AST-identical to the parent file and _features_rls
must be that same body plus the single `self.rls_x = x + (1.0,)` exposure line.

The remote HB25 refit adapter hashes the AST of the method named `_features`; the quoting path calls
the copy. Run after any edit: uv run python experiments/r2-20261107-201000z-online-rls-forecast/tools/check_feature_copy.py
"""
import ast
import copy
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
STRATEGY = HERE / 'strategy_r2vol.py'
PARENT = Path('/Users/Matyas.Krejza/Documents/hackathons/qminers-templated/strategies/hybrid_mm_hb5_r2vol.py')


def funcs(path):
    tree = ast.parse(path.read_text())
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            out[node.name] = node
    return out


def dump(node):
    return ast.dump(node, include_attributes=False)


def main():
    strat = funcs(STRATEGY)
    parent = funcs(PARENT)
    ok = True
    if dump(strat['_features']) != dump(parent['_features']):
        ok = False
        print('FAIL: _features diverged from the parent file (remote refit adapter will reject it)')
    copy_node = copy.deepcopy(strat['_features_rls'])
    exposed = [s for s in copy_node.body
               if isinstance(s, ast.Assign) and dump(s) == dump(ast.parse('self.rls_x = x + (1.0,)').body[0])]
    if len(exposed) != 1:
        ok = False
        print(f'FAIL: expected exactly one `self.rls_x = x + (1.0,)` line in _features_rls, found {len(exposed)}')
    else:
        copy_node.body.remove(exposed[0])
        copy_node.name = '_features'
        if dump(copy_node) != dump(parent['_features']):
            ok = False
            print('FAIL: _features_rls body is not the parent _features body plus the exposure line')
    feats_parent = next(ast.literal_eval(n.value) for n in ast.walk(ast.parse(PARENT.read_text()))
                        if isinstance(n, ast.Assign) and any(getattr(t, 'id', '') == 'FEATS' for t in n.targets))
    feats_strat = next(ast.literal_eval(n.value) for n in ast.walk(ast.parse(STRATEGY.read_text()))
                       if isinstance(n, ast.Assign) and any(getattr(t, 'id', '') == 'FEATS' for t in n.targets))
    if feats_strat != feats_parent:
        ok = False
        print('FAIL: FEATS changed')
    print('OK: _features frozen, _features_rls is the sanctioned copy' if ok else 'see failures above')
    print('_features sha256:', hashlib.sha256(dump(strat['_features']).encode()).hexdigest()[:16])
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
