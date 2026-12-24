import subprocess, sys, unittest
from _helpers import ROOT, needs_yaml


class OfflineEvalsTests(unittest.TestCase):
    @needs_yaml
    def test_offline_evals_pass(self):
        r = subprocess.run([sys.executable, str(ROOT / "evals" / "run_evals.py")], capture_output=True, text=True, timeout=300)
        self.assertEqual(r.returncode, 0, r.stdout[-2000:] + r.stderr)
