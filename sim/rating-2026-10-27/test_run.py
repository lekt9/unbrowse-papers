"""rating run.py: every mechanism spec in the solo, combination and gap tables builds, and stats() is right
(needs numpy, scipy)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import simkit  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for _name in ("sim", "run"):              # every folder has its own sim.py: drop another folder's from the cache
    sys.modules.pop(_name, None)
if simkit.have("numpy", "scipy"):
    import sim  # noqa: E402
    import run  # noqa: E402

FOLDER = "rating-2026-10-27"


@unittest.skipUnless(simkit.have("numpy", "scipy"), "numpy and scipy not installed")
class Runner(unittest.TestCase):
    def test_every_spec_builds(self):
        for table in (run.SOLO, run.COMBO, run.GAPS):
            for name, (spec, params) in table.items():
                self.assertEqual(len(sim.build(spec)), len(spec), name)
                self.assertFalse(set(params) - set(sim.defaults()), name)    # params override model inputs only

    def test_stats(self):
        s = run.stats([1.0, 2.0, 3.0, 4.0, None, float("inf")])        # None and inf are dropped
        self.assertEqual((s["mean"], s["median"], s["n"]), (2.5, 2.5, 4))
        self.assertIsNone(run.stats([None]))


if __name__ == "__main__":
    unittest.main()
