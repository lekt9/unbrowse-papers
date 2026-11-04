"""launch s50.py (spec §50): every scenario overrides only model parameters, and S50 runs a year with eviction on
(needs numpy, scipy)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import simkit  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for _name in ("sim", "run", "s50"):       # every folder has its own sim.py: drop another folder's from the cache
    sys.modules.pop(_name, None)
if simkit.have("numpy", "scipy"):
    import sim  # noqa: E402
    import s50  # noqa: E402


@unittest.skipUnless(simkit.have("numpy", "scipy"), "numpy and scipy not installed")
class S50(unittest.TestCase):
    def test_scenarios_are_model_parameters(self):
        names = set(sim.defaults())
        scen = s50.scenarios()
        self.assertEqual(len(scen), 15 + 3 * 2)
        for name, over in scen.items():
            self.assertFalse(set(over) - names, name)
        self.assertTrue(scen["s50|S50|none"]["evict"])
        self.assertEqual(scen["s50|S50|none"]["founder_keep"], 0.0)

    def test_s50_runs_a_year(self):
        p = {**sim.defaults(), **s50.S50, "months": 12}
        r = sim.run(p, 0)
        self.assertGreater(r["sab_frac"][12], 0.0)
        self.assertLess(r["sab_frac"][12], 1.0)                 # eviction shortens the sabotage window
        q = {**p, "evict": False}
        self.assertEqual(sim.run(q, 0)["sab_frac"][12], 1.0)


if __name__ == "__main__":
    unittest.main()
