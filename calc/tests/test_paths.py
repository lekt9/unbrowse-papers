"""Price and demand paths (calc/models/paths.py), and the Q4 pledge scenarios built on headline.pledge_path."""
import math
import unittest

from _path import ROOT  # noqa: F401
from calc.models.paths import buyer_cost_series, demand_curve, gbm_paths, pledge_scenarios, trigger_month
from calc.params import load


class Paths(unittest.TestCase):
    def test_gbm_is_seeded_and_starts_at_one(self):
        a, b = gbm_paths(3, 30, 0.5, seed=7), gbm_paths(3, 30, 0.5, seed=7)
        self.assertEqual(a, b)
        self.assertEqual([p[0] for p in a], [1.0, 1.0, 1.0])
        self.assertNotEqual(gbm_paths(1, 30, 0.5, seed=8), a[:1])

    def test_buyer_cost_by_unit(self):
        path = [1.0, 2.0, 0.5]
        self.assertEqual(buyer_cost_series(path, "usdc", 1, 0.04), [1.0, 1.0, 1.0])
        self.assertEqual(buyer_cost_series(path, "usd_quoted", 1, 0.04), [1.04, 1.04, 1.04])
        self.assertEqual(buyer_cost_series(path, "unb", 1, 0.0), [1.0, 2.0, 0.25])        # repriced a day late

    def test_demand_and_trigger(self):
        d = demand_curve(6, 100.0, 2, 1.0)
        self.assertEqual(d, [0.0, 0.0, 100.0, 200.0, 400.0, 800.0])
        self.assertEqual(trigger_month(d, 200.0, 2), 4)
        self.assertIsNone(trigger_month(d, 10_000.0, 1))


class PledgeScenarios(unittest.TestCase):
    def test_crash_pins(self):
        r = pledge_scenarios(load())
        self.assertEqual(len(r), 12)                        # 3 paths x 2 modes x 2 quotes
        c = r[("crash", "unb_proportional", "unb")]
        self.assertAlmostEqual(c["min_ratio"], 0.21666666666666662, places=12)
        self.assertEqual(c["short_days"], 49)
        self.assertAlmostEqual(c["liquid_60d"], 0.43, places=12)
        self.assertAlmostEqual(c["locked_x"], 5.0, places=9)
        self.assertAlmostEqual(r[("crash", "usd_anchored", "usd_quoted")]["liquid_60d"], 0.6, places=12)

    def test_frozen_repricing_changes_only_the_unb_quote(self):
        P = load()
        base, frozen = pledge_scenarios(P), pledge_scenarios(P, reprice=10 ** 6)
        for k in base:
            if k[2] == "usd_quoted":
                self.assertEqual(base[k], frozen[k], k)
        self.assertTrue(any(base[k] != frozen[k] for k in base if k[2] == "unb"))
        self.assertTrue(all(math.isfinite(v["min_ratio"]) for v in frozen.values()))


if __name__ == "__main__":
    unittest.main()
