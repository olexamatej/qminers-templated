"""Offline/online parity: the strategies embed the tested feature code and frozen fit coefficients."""

import json
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIGNAL = HERE.parent / 'r1-20261107-125300z-ridge-mid-signal'


def feature_block(text):
    return text[text.index('FEATURES = '):text.index('\n\n\n# pred_1s') if '# pred_1s' in text else None].strip()


class ParityTests(unittest.TestCase):
    def test_feature_code_is_verbatim(self):
        reference = feature_block((SIGNAL / 'features.py').read_text())
        for name in ('strategy.py', 'strategy_r2.py'):
            self.assertEqual(feature_block((HERE / name).read_text()), reference, name)

    def test_coefficients_match_fit_report(self):
        fit = json.loads((SIGNAL / 'fit-report.json').read_text())['horizons']['1.0s']
        for name in ('strategy.py', 'strategy_r2.py'):
            namespace = {}
            text = (HERE / name).read_text()
            start = text.index('COEF = ')
            exec(text[start:text.index('\n\n\nclass ', start)], namespace)
            self.assertEqual(namespace['COEF'], tuple(fit['raw_coef'].values()), name)
            self.assertEqual(namespace['INTERCEPT'], fit['raw_intercept'], name)


if __name__ == '__main__':
    unittest.main()
