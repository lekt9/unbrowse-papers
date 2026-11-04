import os
import pathlib
import unittest

from _path import ROOT
from calc import legacy, market51


FIXTURES = pathlib.Path(__file__).resolve().parent / "fixtures"


class RedTeam(unittest.TestCase):
    def test_S1_to_S8_identical(self):
        # fixtures/redteam_sim.out is a copy of archive/sim/redteam_sim.out (less any ". cargo/env" shell noise), kept
        # here so the test does not depend on the frozen archive's layout; the next test checks the copy is faithful
        old = (FIXTURES / "redteam_sim.out").read_text().strip().splitlines()
        self.assertEqual(legacy.render().strip().splitlines(), old)

    def test_fixture_matches_the_archived_run(self):
        archived = ROOT / "archive/sim/redteam_sim.out"
        if not archived.exists():
            self.skipTest("archive/ not checked out")
        lines = [l for l in archived.read_text().strip().splitlines() if "cargo/env" not in l]
        self.assertEqual((FIXTURES / "redteam_sim.out").read_text().strip().splitlines(), lines)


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
