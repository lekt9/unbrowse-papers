"""contest run.py: every scenario is a valid Params and yields the stats and grid cells its tables print."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import simkit  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for _name in ("sim", "run"):              # every folder has its own sim.py: drop another folder's from the cache
    sys.modules.pop(_name, None)
import sim  # noqa: E402
import run  # noqa: E402

from dataclasses import replace  # noqa: E402

FOLDER = "contest-2026-10-28"


class Runner(unittest.TestCase):
    def test_scenarios_yield_stats_and_grid(self):
        cs = sim
        runner = run
        for name, p in runner.SCENARIOS.items():
            q = replace(p, routes=40, wallets=16, epochs=30, seed=1)
            out = cs.summarise(q, *cs.run(q))
            for k in ("offers", "contests", "right", "wrong_chal", "wrong_inc", "chal_wins", "break_losses", "burned",
                      "fees"):
                self.assertIn(k, out["stats"], (name, k))
            for sk in q.skills:
                for s in q.stakes:
                    self.assertEqual(set(out["grid"][f"{sk}|{s}"]), {"pnl_mean", "ret", "contests_mean"}, name)


if __name__ == "__main__":
    unittest.main()
