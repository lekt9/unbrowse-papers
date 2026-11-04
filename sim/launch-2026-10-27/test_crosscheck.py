"""launch crosscheck.py: the simulator's contract formulas agree with formal/launch_defs.json (needs numpy, scipy)."""
import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import simkit  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


@unittest.skipUnless(simkit.have("numpy", "scipy"), "numpy and scipy not installed")
class CrossCheck(unittest.TestCase):
    def test_zero_mismatches(self):
        out = subprocess.run([sys.executable, "-I", os.path.join(HERE, "crosscheck.py")], capture_output=True, text=True,
                             timeout=600, cwd=simkit.REPO)
        self.assertEqual(out.returncode, 0, out.stdout[-2000:] + out.stderr[-2000:])
        self.assertIn("CROSSCHECK_OK: 0 mismatches", out.stdout)


if __name__ == "__main__":
    unittest.main()
