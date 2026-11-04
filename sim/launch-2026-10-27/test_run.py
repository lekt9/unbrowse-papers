"""launch run.py: every scenario and proposal scenario overrides only model parameters (needs numpy, scipy)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import simkit  # noqa: E402

FOLDER = "launch-2026-10-27"


@unittest.skipUnless(simkit.have("numpy", "scipy"), "numpy and scipy not installed")
class Scenarios(unittest.TestCase):
    def test_every_override_is_a_parameter(self):
        sim = simkit.fresh_import(FOLDER, "sim")
        run = simkit.fresh_import(FOLDER, "run")
        names = set(sim.defaults())
        scen = run.scenarios()
        prop = run.proposal_scenarios()
        self.assertGreater(len(scen), 100)
        for group in (scen, prop):
            for name, over in group.items():
                kw = over[0] if isinstance(over, tuple) else over
                self.assertFalse(set(kw) - names, (name, set(kw) - names))
        import numpy as np
        self.assertEqual(run.first_month(np.array([0.0, 0.2, 0.6, 0.9]), lambda v: v > 0.5), 2)
        self.assertEqual(run.first_month(np.array([0.0, 0.2]), lambda v: v > 0.5), -1)


if __name__ == "__main__":
    unittest.main()
