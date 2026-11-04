"""serving run.py: every scenario overrides only model inputs, and a sample runs briefly (needs numpy)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import simkit  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for _name in ("sim", "run"):              # every folder has its own sim.py: drop another folder's from the cache
    sys.modules.pop(_name, None)
if simkit.have("numpy"):
    import sim  # noqa: E402
    import run  # noqa: E402


FOLDER = "serving-2026-10-28"


@unittest.skipUnless(simkit.have("numpy"), "numpy not installed")
class Runner(unittest.TestCase):
    def test_scenarios_run_briefly(self):
        import numpy
        sv = sim
        runner = run
        scen = runner.scenarios()
        self.assertEqual(len(scen), len(set(scen)))
        for kw in scen.values():                       # every override names a model input
            self.assertFalse(set(kw) - set(sv.DEFAULTS), kw)
        for name in ("seats|a0.3|m2.0", "market|a0.3|m2.0|no liveness rule", "seats|a0.3|m2.0|detection 7"):
            p = dict(sv.DEFAULTS, **scen[name])
            p.update(routes=60, days=30, calls_day=500, t_attack=15)
            with numpy.errstate(invalid="ignore", divide="ignore"):
                out = sv.run(p, 1)
            self.assertIn("ok_post", out, name)


if __name__ == "__main__":
    unittest.main()
