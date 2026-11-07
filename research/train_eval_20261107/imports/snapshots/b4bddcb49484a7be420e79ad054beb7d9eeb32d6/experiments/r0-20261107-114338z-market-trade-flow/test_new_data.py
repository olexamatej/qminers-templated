import json
from pathlib import Path
import tempfile
import subprocess
import sys
import unittest
import prepare_new_data as prep

class NewDataTest(unittest.TestCase):
    def test_new_workspace_manifest_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);tape=d/'new.csv'
            tape.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n0,Insert,b,B,10,100,G\n20,Insert,a,A,10,102,G\n')
            output=prep.prepare(tape,d/'prepared')
            plan=json.loads((output/'split-plan.json').read_text())
            self.assertEqual(plan['windows']['train']['start_us'],5000000)
            self.assertTrue(plan['windows']['final']['reserved'])
            self.assertFalse((output/'fit.json').exists())
            for f in ('run.py','research.py','strategy.py'):compile((output/f).read_text(),f,'exec')
            completed=subprocess.run([sys.executable,str(output/'run.py'),'--help'],capture_output=True,text=True)
            self.assertEqual(completed.returncode,0,completed.stderr)
            audit=list((output/'invocations').iterdir());self.assertEqual(len(audit),1)
            self.assertEqual(json.loads((audit[0]/'status.json').read_text())['exit_code'],0)
            with self.assertRaises(FileExistsError):prep.prepare(tape,output)
    def test_short_tape_is_rejected_without_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);tape=d/'short.csv'
            tape.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n0,Insert,b,B,10,100,G\n1,Insert,a,A,10,102,G\n')
            with self.assertRaises(ValueError):prep.prepare(tape,d/'bad')
            self.assertFalse((d/'bad').exists())

if __name__=='__main__':unittest.main()
