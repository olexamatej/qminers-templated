"""The IOC calibration CLI must work outside the author's original checkout."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]

class CalibrationCLI(unittest.TestCase):
    def test_explicit_plan_and_output_do_not_require_ignored_briefs(self):
        from finalization_tools.learn import h
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            tape = directory/'tape.csv'
            tape.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n0,Insert,b,B,10,99,G\n0,Insert,a,A,10,101,G\n1,Cancel,x,,,,\n')
            plan = {'data': h.manifest(tape, 'synthetic test', 'playground'),
                    'windows': {'train': {'start_us': 0, 'end_us': 1000000, 'reserved': False}}}
            h.dump(directory/'plan.json', plan)
            output = directory/'evidence'
            command = [sys.executable, str(ROOT/'experiments/r0-20261107-115622z-cost-gated-ioc/calibrate.py'),
                       'portable-cli-test', '--plan', str(directory/'plan.json'), '--output', str(output)]
            result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            measured = json.loads((output/'calibration.json').read_text())
            self.assertEqual(measured['no_trade_result']['pnl'], 0)
            self.assertFalse(measured['pass_train_gate'])
            self.assertEqual(json.loads((output/'provenance.json').read_text())['command'], command)
            command[-1] = str(directory/'second-output')
            again = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(again.returncode, 0, again.stderr)
