import random
import unittest

from _path import ROOT  # noqa: F401
from calc import economy as E
from calc.params import load

K = E.K


class Rules(unittest.TestCase):
    def test_reads_protocol_params(self):
        self.assertEqual(K["fees.contributor"], 0.65)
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



class StakeBid(unittest.TestCase):
    """The ladder W mirrors formal/UnbBid.lean (proposed)."""

    def test_ladder_split_later_bounds_flat(self):
        from calc.stakebid import ladder_weight as W
        rng = random.Random(11)
        for _ in range(3000):
            C, a, b = rng.uniform(0, 5e6), rng.uniform(0, 2e6), rng.uniform(0, 2e6)
            M, T, dl = rng.uniform(1, 4), rng.uniform(1e4, 1e6), rng.uniform(0.01, 1)
            self.assertAlmostEqual(W(C, a + b, M, T, dl), W(C, a, M, T, dl) + W(C + a, b, M, T, dl), delta=1e-6 * (a + b) * M + 1e-6)
            self.assertLessEqual(W(C + b, a, M, T, dl), W(C, a, M, T, dl) + 1e-6)
            self.assertGreaterEqual(W(C, a, M, T, dl), a - 1e-6)
            self.assertLessEqual(W(C, a, M, T, dl), M * a + 1e-6)
            self.assertAlmostEqual(W(C, a, 1.0, T, dl), a, delta=1e-6)

    def test_entry_fee_split_and_later(self):
        from calc.stakebid import entry_fee as F
        rng = random.Random(5)
        for _ in range(2000):
            C, a, b = rng.uniform(0, 5e6), rng.uniform(0, 2e6), rng.uniform(0, 2e6)
            fm, T, st = rng.uniform(0.1, 3), rng.uniform(1e4, 1e6), rng.uniform(0.01, 1)
            self.assertAlmostEqual(F(C, a + b, fm, T, st), F(C, a, fm, T, st) + F(C + a, b, fm, T, st), delta=1e-6 * (a + b) * fm + 1e-6)
            self.assertGreaterEqual(F(C + b, a, fm, T, st) + 1e-6, F(C, a, fm, T, st))
            self.assertLessEqual(F(C, a, fm, T, st), fm * a + 1e-6)

    def test_route_shares_never_short_of_collateral(self):
        from calc.stakebid import run_market
        for ex in ("par", "curve"):
            r = run_market(load(), 50, days=240, exit_rule=ex, shock_day=150)
            self.assertEqual(r["underwater"], 0)
            self.assertGreaterEqual(r["reserve_unb"], -1e-6)
            self.assertGreaterEqual(r["share_price"], load()["bid.share_collateral"])

    def test_curve_exit_takes_from_late(self):
        from calc.stakebid import Curve
        c = Curve(1e-6, 0.0)
        early = c.buy(1e6)
        late = c.buy(1e6)
        self.assertGreater(c.sell(early), 1e6)
        self.assertLess(c.value(late), 1e6)

    def test_lapse_pays_sniper_nothing(self):
        from calc.stakebid import run_route
        for v in ("pro_rata", "ladder", "vintage"):
            r = run_route(load(), v, 10, days=120, sniper_usd=2000, lapse=True)
            self.assertEqual(r["sniper_share"], 0.0)



class Psych(unittest.TestCase):
    def test_supply_conserved_with_behaviour(self):
        P = load().with_({"psych.mode": "on", "economy.insider_sell_month": 0.05,
                          "economy.bounty_post_unb_month": 1_000_000, "psych.auto_stake_default": "on"})
        for seed in (1, 2):
            for s in E.simulate(P, seed=seed):
                self.assertAlmostEqual(E.supply_gap(s) / K["supply.total"], 0.0, places=8)

    def test_off_is_deterministic_rational(self):
        P = load().with_({"psych.mode": "off"})
        a, b = E.simulate(P, seed=1), E.simulate(P, seed=7)
        self.assertEqual(a[-1]["price"], b[-1]["price"])

    def test_cutting_every_module_matches_off_without_noise(self):
        on = load().with_({"psych.mode": "on", "psych.daily_vol": 0.0})
        off = load().with_({"psych.mode": "off"})
        a = E.simulate(on, cuts=tuple(E.PSYCH_LINKS))
        b = E.simulate(off)
        self.assertAlmostEqual(a[-1]["price"] / b[-1]["price"], 1.0, places=6)



class SCurve(unittest.TestCase):
    def test_pro_rata_and_flat_usage_match(self):
        from calc import scurve as SC
        P = load().with_({"scurve.horizon_months": 24})
        a, b = SC.run(P), SC.run(P, "usage", 1.0, 1_000, who="earned")
        self.assertAlmostEqual(a["indexer_pool_usd"], b["indexer_pool_usd"], places=6)

    def test_earned_multiplier_pays_indexer_not_sniper(self):
        from calc import scurve as SC
        P = load().with_({"scurve.horizon_months": 24, "scurve.v_max_usd_day": 10})
        base = SC.run(P)
        r = SC.run(P, "usage", 12.0, 1_000, who="earned")
        self.assertGreater(r["indexer_pool_usd"], base["indexer_pool_usd"])
        s0 = SC.run(P, sniper_usd=2000)["sniper_share"]
        s1 = SC.run(P, "usage", 12.0, 1_000, who="earned", sniper_usd=2000)["sniper_share"]
        self.assertLessEqual(s1, s0 + 1e-9)



class Accelerate(unittest.TestCase):
    def test_levers_move_paid_use_the_right_way(self):
        from calc import accelerate as A
        P = load()
        base = A.path(P)["paid"][-1]
        for o in ({"growth.churn_month": 0.3}, {"growth.share_rate": 0.8}, {"accel.seed_sites": 5000},
                  {"accel.fleet_agents": 1000}, {"accel.calls_mult": 2.0}):
            self.assertGreater(A.path(P.with_(o))["paid"][-1], base, o)

    def test_zero_levers_match_defaults(self):
        from calc import accelerate as A
        P = load()
        self.assertEqual(A.path(P)["paid"], A.path(P.with_({"accel.seed_sites": 0, "accel.fleet_agents": 0}))["paid"])


class Auction(unittest.TestCase):
    def test_large_issuance_is_pro_rata(self):
        from calc import scurve as SC
        P = load().with_({"scurve.horizon_months": 24})
        a, b = SC.run(P), SC.run(P, "auction", 1.0, 1e9)      # entry decided by the clearing yield, so near, not equal
        self.assertAlmostEqual(a["indexer_pool_usd"] / b["indexer_pool_usd"], 1.0, delta=1e-3)

    def test_one_day_whale_gets_little(self):
        from calc import scurve as SC
        P = load().with_({"scurve.horizon_months": 36})
        w0 = SC.run(P, whale_usd=20_000, whale_month=18)["whale_share"]
        w1 = SC.run(P, "auction", 12.0, 10, whale_usd=20_000, whale_month=18)["whale_share"]
        self.assertLess(w1, w0 / 5)


class System(unittest.TestCase):
    def test_supply_conserved(self):
        from calc import system as SY
        from calc.economy import K
        P = load().with_(SY.ACCEL).with_({"psych.mode": "on", "accel.months": 24})
        for rule in SY.RULES:
            for snap in SY.run(P, rule):
                self.assertAlmostEqual(snap["supply_check"] / K["supply.total"], 1.0, places=9)

    def test_supply_conserved_with_claimed_bounties(self):
        from calc import system as SY
        from calc.economy import K
        P = load().with_(SY.ACCEL).with_({"system.bounty_mode": "claimed", "accel.months": 24})
        for snap in SY.run(P, "s93"):
            self.assertAlmostEqual(snap["supply_check"] / K["supply.total"], 1.0, places=9)

    def test_usage_curve_puts_stake_ahead_of_traffic(self):
        from calc import curation as C
        P = load().with_({"curation.routes": 120, "curation.months": 48})
        a, b = C.run(P, "pro_rata")[1], C.run(P, "usage", 4.0, 500.0)[1]
        self.assertEqual(a["informed_stake"], 0.0)
        self.assertGreater(b["informed_stake"], 0.0)
        self.assertLess(b["weak_share"], a["weak_share"])

    def test_flat_early_mult_is_pro_rata(self):
        from calc import system as SY
        from calc.economy import K
        P = load().with_(SY.ACCEL).with_({"accel.months": 24})
        k = dict(K)
        k["route_pool.early_multiplier"] = 1
        a, b = SY.run(P, "pro_rata"), SY.run(P, "s93", k=k)
        self.assertAlmostEqual(a[-1]["price"], b[-1]["price"], places=12)
        self.assertAlmostEqual(a[-1]["paid"], b[-1]["paid"], places=6)

    def test_early_mult_matches_spec(self):
        from calc.system import early_mult
        from calc.economy import K
        M, H = K["route_pool.early_multiplier"], K["route_pool.early_halflife"]
        self.assertEqual(early_mult(0), M)
        self.assertAlmostEqual(early_mult(H), 1 + (M - 1) / 2)
        self.assertEqual(early_mult(64 * H), 1.0)
        xs = [early_mult(u) for u in range(0, 5000, 7)]
        self.assertTrue(all(a >= b for a, b in zip(xs, xs[1:])))


if __name__ == "__main__":
    unittest.main()
