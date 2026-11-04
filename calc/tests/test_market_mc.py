"""The vendored market Monte Carlo (calc/market_mc.py, verbatim from archive/sim; never edited): its helpers on their
own, and a fast experiment reproducing the archived RESULTS.md section byte for byte."""
import random
import unittest

from _path import ROOT  # noqa: F401
from calc import market51
from calc import market_mc as mm


class Helpers(unittest.TestCase):
    def test_payer_weight_saturates(self):
        self.assertEqual(mm.g(90, 10_000, 20), 1.0)
        self.assertEqual(mm.g(400, 1e6, 500), 1.0)
        self.assertAlmostEqual(mm.g(45, 5_000, 10), 0.125)
        self.assertEqual(mm.g(0, 10_000, 20), 0.0)

    def test_honest_payers_are_seeded_weights_in_unit_interval(self):
        a = mm.honest_payers(random.Random(3), n=50)
        self.assertEqual(a, mm.honest_payers(random.Random(3), n=50))
        self.assertTrue(all(0.0 <= w <= 1.0 for w in a))

    def test_formatters(self):
        self.assertEqual(mm.pct(0.256), "26%")
        self.assertEqual(mm.mean_ci([2.0]), "2.00")
        self.assertEqual(mm.mean_ci([1.0, 3.0]), "2.00 ± 1.96")         # 1.96 x stdev 1.414 / sqrt 2


class Reproduction(unittest.TestCase):
    def test_e6_matches_the_archive(self):
        new = market51.run_old(["e6"]).strip()
        self.assertTrue(new.startswith("## E6."))
        self.assertEqual(new, market51.recorded_section("e6"))


if __name__ == "__main__":
    unittest.main()
