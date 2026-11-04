"""contest sim.py: a small seeded run's contest counts are pinned and add up."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import simkit  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for _name in ("sim",):              # every folder has its own sim.py: drop another folder's from the cache
    sys.modules.pop(_name, None)
import sim  # noqa: E402

FOLDER = "contest-2026-10-28"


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


if __name__ == "__main__":
    unittest.main()
