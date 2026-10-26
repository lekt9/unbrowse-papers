"""Seat ring corrections of 26 Oct 2026: hypergeometric capture, shared holders, ERC-8004 grinding, rebuild-cost prize."""
import math
import unittest

from _path import ROOT  # noqa: F401
from calc import legacy
from calc.headline import (capture_fraction, capture_fraction_binomial, map_prize, map_routes, rebuild_per_route,
                           route_rebuild, seats_needed)
from calc.params import load
from calc.ring import grind_mc, grind_registrations, realised_shares


class Ring(unittest.TestCase):
    def test_hypergeometric_matches_exact_ring_sampler(self):
        # red team S2's own ring sampler (5 nearest positions, seed 2026) against the closed form
        for r in legacy.s2_rows():
            self.assertAlmostEqual(capture_fraction(r["N"], r["M"]), r["cap"], delta=0.02, msg=(r["N"], r["M"]))

    def test_hypergeometric_vs_binomial_sides(self):
        # without replacement the tail is thinner below half the positions and fatter above
        self.assertLess(capture_fraction(20, 10), capture_fraction_binomial(20, 10))
        self.assertGreater(capture_fraction(20, 30), capture_fraction_binomial(20, 30))
        self.assertAlmostEqual(capture_fraction(200, 200), 0.5, places=12)
        self.assertAlmostEqual(capture_fraction(10 ** 6, 10 ** 6 // 3), capture_fraction_binomial(10 ** 6, 10 ** 6 // 3),
                               places=5)

    def test_seats_needed_is_the_least_integer(self):
        for h, share in ((20, 0.5), (200, 0.5), (200, 0.97), (2000, 0.2), (7, 0.9)):
            m = seats_needed(h, share)
            self.assertGreaterEqual(capture_fraction(h, m), share)
            self.assertLess(capture_fraction(h, m - 1), share)

    def test_realised_share_mean_and_spread(self):
        s = realised_shares(200, 200, 1019, 40, 2026)
        self.assertAlmostEqual(sum(s) / len(s), capture_fraction(200, 200), delta=0.02)
        sd = (sum((x - 0.5) ** 2 for x in s) / len(s)) ** 0.5
        self.assertGreater(sd, (0.25 / 1019) ** 0.5)       # shared holders: wider than independent routes

    def test_grinding_formula(self):
        self.assertAlmostEqual(grind_registrations(12), 13.0)          # 13H/12 for 3 of 5
        for h in (20, 200):
            self.assertAlmostEqual(grind_mc(h, 4000, 1) / grind_registrations(h), 1.0, delta=0.05)


class MapPrize(unittest.TestCase):
    def test_prize_is_rebuild_cost_times_routes(self):
        P = load()
        self.assertNotIn("mapvalue.usd", P)
        self.assertEqual(map_routes(P), round(641 * 1.59))
        self.assertAlmostEqual(route_rebuild(P), 2.38 * (0.159 + 41.4 / 3600 * 0.09))
        self.assertAlmostEqual(map_prize(P), map_routes(P) * route_rebuild(P))
        big = P.with_({"market.sites": 1_000_000})
        self.assertAlmostEqual(map_prize(big) / map_prize(P), map_routes(big) / map_routes(P))
        self.assertEqual(rebuild_per_route(1, 0.0, 3600, 0.09), 0.09)


if __name__ == "__main__":
    unittest.main()
