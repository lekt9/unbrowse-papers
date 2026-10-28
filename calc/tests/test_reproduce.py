import os
import unittest

from _path import ROOT
from calc import legacy, market51


class RedTeam(unittest.TestCase):
    def test_S1_to_S8_identical(self):
        old = [l for l in (ROOT / "archive/sim/redteam_sim.out").read_text().strip().splitlines() if "cargo/env" not in l]
        self.assertEqual(legacy.render().strip().splitlines(), old)


class Market(unittest.TestCase):
    def test_fast_experiments_identical(self):
        for name, same, diff in market51.compare(["e4", "e6", "e7"]):
            self.assertTrue(same, f"{name}: {diff}")

    @unittest.skipUnless(os.environ.get("CALC_SLOW"), "set CALC_SLOW=1 to run E1-E9 (~70 s)")
    def test_all_experiments_identical(self):
        for name, same, diff in market51.compare(["e1", "e2", "e3", "e5", "e8", "e9"]):
            self.assertTrue(same, f"{name}: {diff}")


if __name__ == "__main__":
    unittest.main()
