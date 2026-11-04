"""design-opt optimize.py: the joint search is deterministic and reproduces RESULTS.md."""
import pathlib
import sys
import unittest

SIM = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SIM))
import simkit  # noqa: E402

FOLDER = "design-opt-2026-10-26"


class Search(unittest.TestCase):
    def test_reproduces_its_tables(self):
        stdout, out = simkit.run_copy(FOLDER, "optimize.py")
        self.assertIn("DESIGN_OPT_DONE", stdout)
        self.assertEqual(pathlib.Path(out, "RESULTS.md").read_text(), (SIM / FOLDER / "RESULTS.md").read_text())


if __name__ == "__main__":
    unittest.main()
