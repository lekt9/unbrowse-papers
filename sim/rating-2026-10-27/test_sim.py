"""rating sim.py: small seeded runs of the baseline and of canaries (M3) are pinned, and a mechanism changes the
outcome (needs numpy, scipy)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import simkit  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for _name in ("sim",):              # every folder has its own sim.py: drop another folder's from the cache
    sys.modules.pop(_name, None)
if simkit.have("numpy", "scipy"):
    import sim  # noqa: E402

FOLDER = "rating-2026-10-27"
SMALL = {"days": 60, "n_routes": 150}


@unittest.skipUnless(simkit.have("numpy", "scipy"), "numpy and scipy not installed")
class Rating(unittest.TestCase):
    def setUp(self):
        self.r = sim

    def test_baseline_small_run(self):
        o = self.r.run_one(["M0"], SMALL, 0)
        self.assertEqual(o["calls"], 150235)
        for k, v in (("served_bad", 0.004180117815422504), ("harm_total", 0.00551802176590009),
                     ("subtle_days", 2.9375)):
            self.assertAlmostEqual(o[k], v, delta=1e-6 * v, msg=k)

    def test_canaries_cut_harm(self):
        base, m3 = self.r.run_one(["M0"], SMALL, 0), self.r.run_one(["M3"], SMALL, 0)
        self.assertAlmostEqual(m3["harm_total"], 0.004128615043390542, delta=1e-9)
        self.assertLess(m3["harm_total"], base["harm_total"])
        self.assertLess(m3["subtle_days"], base["subtle_days"])

    def test_build_reads_mechanism_specs(self):
        mechs = self.r.build(["M0", ["M3", {"f": 0.05}]])
        self.assertEqual([m.key for m in mechs], ["M0", "M3"])
        with self.assertRaises(KeyError):
            self.r.build(["M999"])


if __name__ == "__main__":
    unittest.main()
