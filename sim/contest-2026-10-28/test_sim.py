"""contest sim.py: a small seeded run's contest counts are pinned and add up."""
import unittest

import sim


class Contest(unittest.TestCase):
    def test_small_contest_counts(self):
        cs = sim
        p = cs.Params(routes=60, wallets=20, epochs=90, seed=1)
        w, st = cs.run(p)
        stats = cs.summarise(p, w, st)["stats"]
        self.assertEqual({k: stats[k] for k in ("offers", "contests", "right", "wrong_inc", "wrong_chal", "chal_wins")},
                         {"offers": 346, "contests": 41, "right": 37, "wrong_inc": 4, "wrong_chal": 0, "chal_wins": 1})
        self.assertEqual(stats["right"] + stats["wrong_inc"] + stats["wrong_chal"], stats["contests"])

    def test_no_burn_burns_nothing(self):
        cs = sim
        p = cs.Params(routes=60, wallets=20, epochs=60, seed=2, burn=0.0)
        stats = cs.summarise(p, *cs.run(p))["stats"]
        self.assertEqual(stats["burned"], 0)
