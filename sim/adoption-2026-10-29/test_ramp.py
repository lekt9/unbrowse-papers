"""adoption ramp.py: a new contributor's first months, pinned, and counting fees at claim beats counting at vesting."""
import pathlib
import unittest

import simkit

import ramp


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
        _, out = simkit.run_copy(__file__, "ramp.py")
        self.assertEqual(pathlib.Path(out, "tables.md").read_text(), pathlib.Path(__file__).with_name("tables.md").read_text())
