"""A transient scheduler failure must not tear down the public endpoint."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


class IngressTests(unittest.TestCase):
    def test_scheduler_timeout_does_not_stop_ingress(self):
        source = (Path(__file__).parents[1] / 'runner/ingress.sh').read_text()
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / 'tools').mkdir()
            script = source.replace('/scratch/project/atr-26-7/xwitpe00/qminers-runner', str(root))
            (root / 'ingress.sh').write_text(script)
            commands = {
                'ssh': '#!/bin/sh\nexec /bin/sleep 60\n',
                'tools/cloudflared': '#!/bin/sh\nexec /bin/sleep 60\n',
                'sleep': '#!/bin/sh\nexec /bin/sleep 0.01\n',
                'squeue': '''#!/bin/sh
count=$(cat calls 2>/dev/null || echo 0)
count=$((count + 1))
echo "$count" > calls
case "$count" in
1) echo cn3;;
2) echo 'scheduler timed out' >&2; exit 1;;
3) echo RUNNING;;
*) exit 0;;
esac
''',
            }
            for name, text in commands.items():
                path = root / name
                path.write_text(text)
                path.chmod(0o700)
            result = subprocess.run(['bash', str(root / 'ingress.sh'), '123'],
                                    env={**os.environ, 'PATH': str(root) + ':' + os.environ['PATH']},
                                    capture_output=True, text=True, timeout=5)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertGreaterEqual(int((root / 'calls').read_text()), 4,
                                    'Ingress exited on the transient scheduler error')


if __name__ == '__main__':
    unittest.main()
