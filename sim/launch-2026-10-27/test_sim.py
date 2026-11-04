"""launch sim.py: a 12-month run is pinned, the pool keeps its ledger, and the contract formulas hold (needs numpy,
scipy)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import simkit  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for _name in ("sim",):              # every folder has its own sim.py: drop another folder's from the cache
    sys.modules.pop(_name, None)
if simkit.have("numpy", "scipy"):
    import sim  # noqa: E402

FOLDER = "launch-2026-10-27"


@unittest.skipUnless(simkit.have("numpy", "scipy"), "numpy and scipy not installed")
class Launch(unittest.TestCase):
    def setUp(self):
        self.s = sim

    def test_twelve_months_seed_0(self):
        p = self.s.defaults()
        p["months"] = 12
        r = self.s.run(p, 0)
        pinned = {"price": 0.0005317454912943711, "founder_bonded": 0.4878048780487805, "indexers": 14.0,
                  "bond_usd": 1.0634909825887422, "cap50_ratio": 0.09580118478184435}
        for k, v in pinned.items():
            self.assertAlmostEqual(float(r[k][12]), v, delta=1e-6 * abs(v), msg=k)
        self.assertEqual(r["_final"]["n_indexers_ever"], 33)
        self.assertAlmostEqual(float(r["_final"]["burned"]) + float(r["reserve_left"][12]), 38834642.5982485
                               + 50109643.2351817, delta=1.0)

    def test_pool_moves_are_in_the_ledger(self):
        L = self.s.ledger_new(1000.0, pool=400.0, outside=600.0, buyer=0.0)
        pool = self.s.AmmPool(400.0, 400.0, 0.01, L)
        got = pool.buy(100.0, "buyer")
        self.assertAlmostEqual(L["buyer"], got)
        self.assertAlmostEqual(L["pool"], pool.x)
        self.assertAlmostEqual(pool.fees_usdc, 1.0)
        self.assertLess(pool.sell(got, "buyer"), 100.0)            # the round trip pays the fee twice
        price, k = pool.y / pool.x, pool.x * pool.y
        pool.move_price(4.0)                                         # outside trade: price x4, product kept
        self.assertAlmostEqual(pool.y / pool.x, 4.0 * price)
        self.assertAlmostEqual(pool.x * pool.y, k)
        self.assertAlmostEqual(L["pool"] + L["outside"] + L["buyer"], 1000.0)
        with self.assertRaises(self.s.LedgerError):
            self.s.ledger_move(L, "buyer", "outside", L["buyer"] + 1.0)

    def test_params_table_is_lazy_and_cites_calc(self):
        t = self.s.params_table()
        self.assertIs(self.s.params_table(), t)
        self.assertEqual(t["supply"]["v"], self.s.calc_params()["supply.total_unb"])
        self.assertTrue(t["supply"]["src"].startswith("calc/params.toml supply.total_unb"))
        self.assertEqual(self.s.defaults()["months"], 48)


if __name__ == "__main__":
    unittest.main()
