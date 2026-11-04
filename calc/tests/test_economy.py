import random
import unittest

from _path import ROOT  # noqa: F401
from calc import economy as E
from calc.params import load

K = E.K


class Rules(unittest.TestCase):
    def test_reads_protocol_params(self):
        self.assertEqual(K["fees.contributor"], 0.55)
        self.assertIn("route_pool.entry_share", K)
        self.assertNotIn("route_pool.check_every", K)          # retired by spec §91

    def test_line_flow_conserves(self):
        rng = random.Random(7)
        for _ in range(5000):
            p = rng.randint(1, 10**9)
            for counted in (True, False):
                f = E.line_flow(p, counted, rng.random() < 0.5, rng.random())
                self.assertEqual(sum(f.values()), p)
                self.assertTrue(all(v >= 0 for v in f.values()))

    def test_withholding_half_no_target(self):
        for c in range(0, 5000):
            paid, w = E.withhold(c)
            self.assertEqual(paid + w, c)
            self.assertLessEqual(c, 2 * paid)

    def test_withheld_by_route_dust_bound(self):
        rng = random.Random(3)
        for _ in range(2000):
            n = rng.randint(1, 12)
            paid = [rng.randint(0, 10**6) for _ in range(n)]
            w = rng.randint(0, 10**9)
            shares, dust = E.withheld_by_route(w, paid)
            self.assertEqual(sum(shares) + dust, w)
            if sum(paid):
                self.assertLess(dust, n)

    def test_pool_and_fraud(self):
        pay, dust = E.pool_payout(1000, [1, 2, 3])
        self.assertEqual(sum(pay) + dust, 1000)
        rep, burned, taken = E.fraud_forfeit(100, [500, 700, 300])
        self.assertEqual(rep + burned, 100)
        self.assertLessEqual(sum(taken), int(K["fraud.backing_cap"]) * 100)
        self.assertEqual(E.fraud_forfeit(0, [500])[2], [0])   # a fresh wallet takes nobody's stake

    def test_bounty_and_skill_conserve(self):
        for x in (1000, 12345, 10**9):
            r = E.bounty_release(x)
            self.assertEqual(sum(r.values()), x)
        for p in (1, 999, 10**6):
            self.assertEqual(sum(E.skill_split(p).values()), p)

    def test_wash_never_free(self):
        self.assertLess(E.wash_return(1.0, True, True, True), 1.0)


class Simulation(unittest.TestCase):
    def test_supply_conserved_every_month(self):
        P = load().with_({"economy.insider_sell_month": 0.05, "economy.bounty_post_unb_month": 2_000_000,
                          "economy.fraud_forfeit_month": 0.002, "economy.trade_tax_mode": "on_top"})
        for s in E.simulate(P):
            self.assertAlmostEqual(E.supply_gap(s) / K["supply.total"], 0.0, places=9)

    def test_cuts_run_and_matter(self):
        P = load()
        base, rows = E.loop_effects(P)
        self.assertEqual({r["link"] for r in rows}, set(E.LINKS))
        top = next(r for r in rows if r["link"] == "topup")
        self.assertLess(top[24]["staked"], 0)

    def test_lapse_pays_dormant_nothing(self):
        s = E.month(E.simulate(load(), dormant_rule="lapse:30"), 24)
        self.assertEqual(s["pool_earned"]["verifier_dormant"], 0.0)


if __name__ == "__main__":
    unittest.main()
