"""serving sim.py: bait and switch on a small market and on seats, pinned (needs numpy)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import simkit  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for _name in ("sim",):              # every folder has its own sim.py: drop another folder's from the cache
    sys.modules.pop(_name, None)
if simkit.have("numpy"):
    import sim  # noqa: E402


FOLDER = "serving-2026-10-28"


@unittest.skipUnless(simkit.have("numpy"), "numpy not installed")
class Serving(unittest.TestCase):
    def test_bait_and_switch_small_run(self):
        import numpy
        sv = sim
        pinned = {"market": (0.8988587038495701, 0.9911009066684543, 0.03567216184542949),
                  "seats": (0.921379541269044, 0.9955801104972376, 0.014159773557971869)}
        for design, (first, ok, dark) in pinned.items():
            p = dict(sv.DEFAULTS, design=design, routes=200, days=60, calls_day=2000, attack_share=0.2, t_attack=30)
            with numpy.errstate(invalid="ignore"):          # the pre-attack window is empty in a 60-day run
                out = sv.run(p, 1)
            for k, v in (("first_post", first), ("ok_post", ok), ("dark_default_post", dark)):
                self.assertAlmostEqual(float(out[k]), v, delta=1e-9, msg=(design, k))

    def test_no_attack_no_dark_defaults_on_seats(self):
        import numpy
        sv = sim
        p = dict(sv.DEFAULTS, design="seats", routes=100, days=40, calls_day=1000, attack_share=0.0, t_attack=20)
        with numpy.errstate(invalid="ignore"):
            out = sv.run(p, 2)
        self.assertGreater(float(out["ok_post"]), 0.9)


if __name__ == "__main__":
    unittest.main()
