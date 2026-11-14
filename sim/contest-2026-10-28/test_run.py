"""contest run.py: every scenario is a valid Params and yields the stats and grid cells its tables print."""
import unittest

import sim
import run

from dataclasses import replace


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
