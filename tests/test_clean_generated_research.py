import json
import hashlib
from pathlib import Path
import subprocess
import tempfile
import unittest

from tools.clean_generated_research import clean


class Cleanup(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        subprocess.run(['git','init','--quiet',str(self.root)],check=True)
        (self.root/'.gitignore').write_text('build/\n*.so\nlogs/\n')

    def record(self,name='run1',status='completed',final=False):
        d=self.root/'experiments/runs'/name;d.mkdir(parents=True)
        request={'candidate':{'source_sha256':{'build_native.py':'a'*64,
                    'simulator/captured.so':hashlib.sha256(b'payload').hexdigest()}},
                 'final':final,'segment':{'name':'test' if final else 'train'},
                 'evaluation':{'protocol':'expanding-walk-forward-v1'}}
        for name in ('build_native.py','experiment_tools/hb25.py'):
            f=d/'source'/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b'captured input')
            request['candidate']['source_sha256'][name]=hashlib.sha256(f.read_bytes()).hexdigest()
        (d/'request.json').write_text(json.dumps(request))
        (d/'outcome.json').write_text('DO NOT READ FINAL' if final else json.dumps({
            'status':status,'planned_folds':1,'completed_folds':1}))
        fit=d/'folds/1/fit.json';fit.parent.mkdir(parents=True);fit.write_text('{"coef":[]}')
        for name in ('source/build/engine.o','source/simulator/captured.so','source/simulator/generated.so'):
            f=d/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b'payload')
        cache=self.root/'logs/experiments'/d.name/'training';cache.mkdir(parents=True)
        (cache/'features.npy').write_bytes(b'regenerable cache')
        (self.root/'logs/experiments'/d.name/'trades.csv').write_bytes(b'original full log')
        return d,cache

    def test_dry_run_and_apply_preserve_inputs_results_full_logs_and_are_idempotent(self):
        d,cache=self.record()
        original=(d/'request.json').read_bytes()
        dry=clean(self.root)
        self.assertFalse(dry['applied']);self.assertEqual(len(dry['targets']),3)
        self.assertTrue((d/'source/build/engine.o').exists());self.assertTrue(cache.exists())
        applied=clean(self.root,apply=True)
        self.assertEqual(dry['bytes'],applied['bytes'])
        self.assertFalse(cache.exists());self.assertFalse((d/'source/build').exists())
        self.assertTrue((d/'source/simulator/captured.so').exists())
        self.assertFalse((d/'source/simulator/generated.so').exists())
        self.assertEqual((d/'request.json').read_bytes(),original)
        self.assertTrue((d/'outcome.json').exists())
        self.assertTrue((self.root/'logs/experiments/run1/trades.csv').exists())
        self.assertEqual(clean(self.root,apply=True)['targets'],[])

    def test_unfinished_failed_final_and_unknown_cache_contents_are_not_removed(self):
        for name,status,final in (('busy','unfinished',False),('failed','failed',False),('test','completed',True)):
            self.record(name,status,final)
        d,cache=self.record('unknown')
        (cache/'unrecognized-original.csv').write_bytes(b'keep')
        selected=clean(self.root,apply=True)
        self.assertTrue(cache.exists())
        self.assertFalse(any(t['path'].startswith(('experiments/runs/busy/','experiments/runs/failed/',
                                                   'experiments/runs/test/')) for t in selected['targets']))

    def test_tracked_generated_files_and_symlink_targets_are_preserved(self):
        d,cache=self.record()
        subprocess.run(['git','-C',str(self.root),'add','--force','experiments/runs/run1/source/build/engine.o'],check=True)
        (cache/'link.npy').symlink_to(d/'source/simulator/captured.so')
        clean(self.root,apply=True)
        self.assertTrue((d/'source/build/engine.o').exists());self.assertTrue(cache.exists())

    def test_another_candidates_captured_cache_is_protected(self):
        d,cache=self.record()
        configs=self.root/'experiments/configs';configs.mkdir()
        (configs/'other.json').write_text(json.dumps({'source_sha256':{
            'logs/experiments/run1/training/features.npy':'c'*64}}))
        clean(self.root,apply=True)
        self.assertTrue((cache/'features.npy').exists())

    def test_missing_rebuild_source_and_fit_receipts_preserve_generated_outputs(self):
        d,cache=self.record()
        (d/'source/build_native.py').unlink()
        (d/'folds/1/fit.json').unlink()
        clean(self.root,apply=True)
        self.assertTrue((d/'source/build/engine.o').exists())
        self.assertTrue((d/'source/simulator/generated.so').exists())
        self.assertTrue(cache.exists())


if __name__=='__main__':unittest.main()
