"""adoption ramp.py: a new contributor's first months, pinned, and counting fees at claim beats counting at vesting."""
import pathlib
import os
import sys
import unittest

SIM = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SIM))
import simkit  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for _name in ("ramp",):              # every folder has its own sim.py: drop another folder's from the cache
    sys.modules.pop(_name, None)
import ramp  # noqa: E402

FOLDER = "adoption-2026-10-29"


class Ramp(unittest.TestCase):
    def setUp(self):
        self.r = ramp

    def test_ten_dollars_a_day_claimed_next_epoch(self):
        out = self.r.run(10.0, 1)
        self.assertEqual(out["full_day"], 13)
        self.assertAlmostEqual(out["fees_30"], 237.79968, places=6)
        self.assertAlmostEqual(out["withdrawable_90"], 331.7064906666667, places=9)
        self.assertEqual(out["demand_90"], 900.0)

    def test_counting_at_claim_ramps_faster(self):
        claim, vest = self.r.run(10.0, 1), self.r.run(10.0, self.r.VEST)
        self.assertLessEqual(claim["full_day"], vest["full_day"])
        self.assertGreater(claim["fees_30"], vest["fees_30"])

    def test_script_reproduces_its_tables(self):
        _, out = simkit.run_copy(FOLDER, "ramp.py")
        self.assertEqual(pathlib.Path(out, "tables.md").read_text(), (SIM / FOLDER / "tables.md").read_text())


if __name__ == "__main__":
    unittest.main()
