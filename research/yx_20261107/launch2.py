"""Use the existing remote upload service sandbox on its current allocation."""
from pathlib import Path
import importlib.util
import shutil
import subprocess

root=Path(__file__).resolve().parent
service_root=Path('/scratch/project/atr-26-7/xwitpe00/qminers-runner')
spec=importlib.util.spec_from_file_location('upload_service',service_root/'repo/runner/service.py')
service=importlib.util.module_from_spec(spec);spec.loader.exec_module(service)
(root/'data/snapshots').symlink_to('/data')
shutil.copytree(service_root/'runtime/native-cache',root/'native-cache')
command=service.sandbox_command(service_root/'runtime',root)
assert command[-3:]==[str(root/'service.py'),'_evaluate',str(root)]
command=command[:-3]+[str(root/'research/yx_20261107/remote2.py')]
raise SystemExit(subprocess.run(['srun','--jobid=50934','--overlap','--nodes=1','--ntasks=1',
                                '--cpus-per-task=20',*command]).returncode)
