"""stake-share sim.py: a small seeded run is pinned, and a seed reproduces itself."""
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import simkit  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for _name in ("sim",):              # every folder has its own sim.py: drop another folder's from the cache
    sys.modules.pop(_name, None)
import sim  # noqa: E402

FOLDER = "stake-share-2026-10-28"


class StakeShare(unittest.TestCase):
    def setUp(self):
        self.ss = sim

    def test_stake_backs_share_90_days(self):
        p = self.ss.Params(design="backs", days=90, seed=1)
        out = self.ss.summarise(p, *self.ss.run(p))
        pinned = {"fail_rate_90": 0.09908358297118265, "top10_fee_share": 0.6871184894406402,
                  "top10_stake_share": 0.41920194082571227, "unb_locked_m": 6.4370309528565315,
                  "withheld_share_of_claims": 0.31739725038320815}
        for k, v in pinned.items():
            self.assertAlmostEqual(out[k], v, delta=1e-9 * max(1.0, abs(v)), msg=k)

    def test_same_seed_same_result(self):
        p = self.ss.Params(design="buys", days=60, seed=3)
        a, b = self.ss.summarise(p, *self.ss.run(p)), self.ss.summarise(p, *self.ss.run(p))
        self.assertEqual(a.keys(), b.keys())
        for k in a:
            self.assertTrue(a[k] == b[k] or (math.isnan(a[k]) and math.isnan(b[k])), k)

    def test_stake_backing_share_withholds_more_than_today(self):
        w = {}
        for design in ("today", "backs"):
            p = self.ss.Params(design=design, days=60, seed=2)
            w[design] = self.ss.summarise(p, *self.ss.run(p))["withheld_share_of_claims"]
        self.assertGreater(w["backs"], w["today"])
        self.assertAlmostEqual(w["today"], 0.05291056148469586, delta=1e-9)


if __name__ == "__main__":
    unittest.main()
