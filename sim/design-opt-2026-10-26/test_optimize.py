"""design-opt optimize.py: the joint search is deterministic and reproduces RESULTS.md."""
import pathlib
import unittest

import simkit


class Search(unittest.TestCase):
    def test_reproduces_its_tables(self):
        stdout, out = simkit.run_copy(__file__, "optimize.py")
        self.assertIn("DESIGN_OPT_DONE", stdout)
        self.assertEqual(pathlib.Path(out, "RESULTS.md").read_text(), pathlib.Path(__file__).with_name("RESULTS.md").read_text())
