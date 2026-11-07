"""Two isolated behavioral faults against the retained synthetic checks."""

import importlib.util
import io
from pathlib import Path
import tempfile
import unittest


HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('t21_checks', HERE / 'test_strategy.py')
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)
original_source = checks.SOURCE
original = original_source.read_text()
faults = [
    ('exclude_buy_ties', 'imbalance >= 0', 'imbalance > 0',
     'test_positive_negative_and_ties_at_fixed_zero', 'AssertionError: Lists differ'),
    ('replace_pending_cancel', 'if active_id is not None:',
     'if active_id is not None and not self.core.orders[active_id].cancel_pending:',
     'test_pending_cancel_blocks_same_side_send_when_other_side_absent',
     'must not replace a live or in-flight order'),
]


def run_case(name):
    output = io.StringIO()
    result = unittest.TextTestRunner(stream=output, verbosity=2).run(
        unittest.TestSuite([checks.TouchImbalanceChecks(name)]))
    return result, output.getvalue()


for name, old, new, case, expected_failure in faults:
    baseline, output = run_case(case)
    assert baseline.wasSuccessful(), output
    assert original.count(old) == 1
    try:
        with tempfile.TemporaryDirectory(prefix='t21-mutant-') as directory:
            checks.SOURCE = Path(directory) / 'strategy.py'
            checks.SOURCE.write_text(original.replace(old, new))
            mutant, output = run_case(case)
            assert mutant.testsRun == 1 and len(mutant.failures) == 1 and not mutant.errors, output
            assert expected_failure in output, output
            print(f'{name}: baseline PASS; isolated mutant detected on intended behavioral assertion')
            print(output)
    finally:
        checks.SOURCE = original_source
    restored, output = run_case(case)
    assert restored.wasSuccessful(), output
    print(f'{name}: restored PASS')
assert original_source.read_text() == original
print('2/2 isolated faults detected; baseline/restored checks pass; source unchanged')
