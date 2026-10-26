import math
import random
import unittest

from _path import ROOT  # noqa: F401
from calc.headline import (SPLITS, capture_fraction, cp_cost_to_buy_value, cp_round_trip, pledge_path, price_path,
                           refund_padding)
from calc.legacy import capture_mc
from calc.models import Pool, self_pay_loss, vested
from calc.params import load


class Pool_(unittest.TestCase):
    def test_closed_form_matches_pool(self):
        for depth in (1e4, 1e5, 1e6):
            for v in (10, 1000, 0.5 * depth):
                p = Pool.at(1.0, depth, 0.005)
                self.assertAlmostEqual(p.buy_unb(v), cp_cost_to_buy_value(v, depth, 0.005), places=6)

    def test_round_trip_without_fee_is_free(self):
        paid, got = cp_round_trip(5000, 1e5, 0.0)
        self.assertAlmostEqual(paid, got, places=6)

    def test_draining_is_unbounded(self):
        self.assertTrue(math.isinf(cp_cost_to_buy_value(1e5, 1e5, 0.0)))


class Split(unittest.TestCase):
    def test_splits_conserve(self):
        # Lean split_conserves (A16): shares add up to the price
        for s in SPLITS.values():
            self.assertAlmostEqual(sum(s), 1.0)

    def test_self_pay_matches_A16(self):
        # Lean wash_route_only, wash_real_site, wash_own_site, wash_own_everything
        self.assertAlmostEqual(self_pay_loss("60/30/10", False, False), 0.4)
        self.assertAlmostEqual(self_pay_loss("60/30/10", False, True), 0.3)
        self.assertAlmostEqual(self_pay_loss("60/30/10", True, False), 0.1)
        self.assertAlmostEqual(self_pay_loss("60/30/10", True, True), 0.0)


class Seats(unittest.TestCase):
    def test_binomial_tracks_ring_mc(self):
        rng = random.Random(7)
        for N, M in ((20, 30), (200, 300), (200, 1000)):
            mc, _ = capture_mc(rng, N, M, routes=1000, trials=5)
            self.assertLess(abs(mc - capture_fraction(N, M)), 0.04)


class Vesting(unittest.TestCase):
    def test_A24(self):
        # Lean vest_zero_before_cliff, vest_le_total, vest_monotone, vest_full_at_end
        T = 300e6
        v = [vested(T, m) for m in range(0, 61)]
        self.assertEqual(v[11], 0.0)
        self.assertTrue(all(a <= b for a, b in zip(v, v[1:])))
        self.assertTrue(all(x <= T for x in v))
        self.assertEqual(v[48], T)


class Pledge(unittest.TestCase):
    def test_fills_in_two_months_from_zero(self):
        # §9 / A18: pledge = 30 days of earnings, filled at half of each claim
        days, s, a = 0, 0.0, 10.0
        while s < 30 * a:
            s += min(0.5 * a, 30 * a - s)
            days += 1
        self.assertEqual(days, 60)

    def test_proportional_bond_is_price_invariant_without_repricing(self):
        r = pledge_path(price_path("crash"), "unb_proportional", "unb", 1.0, 0.0, 0.5, 10.0, 10 ** 6)
        self.assertAlmostEqual(min(r["ratio"]), 1.0)
        self.assertEqual(r["short_days"], 0)


class Refund(unittest.TestCase):
    def test_padding_keeps_rate_under_bound(self):
        # Lean refund_avoidance_bounded holds over all lines; padding keeps failures <= 25% of them
        r = refund_padding(2000, 0.01, 0.1, 0.25, 20, 0.006, 10_000)
        self.assertLessEqual(2000 / (2000 + r["padding_lines"]), 0.25 + 1e-12)
        self.assertGreater(r["avoided_share"], 0.25)


class Params(unittest.TestCase):
    def test_every_param_has_a_source(self):
        P = load()
        for k in P:
            self.assertTrue(P.src[k].strip(), k)


if __name__ == "__main__":
    unittest.main()
