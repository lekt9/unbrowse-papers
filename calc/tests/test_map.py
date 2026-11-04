"""Map size over time (Lewis, 26 Oct 2026): sites(t) grows from today's registry toward the indexable web; R(t), k = 5R/N
and the map prize follow it; rebuild cost per route is measured, scripted or model-driven."""
import math
import unittest

from _path import ROOT  # noqa: F401
from calc.headline import (CEILING, MAP_MONTHS, horizon, map_holders, map_peak, map_prize, map_routes, map_sites,
                           route_rebuild, routes_per_holder, sites_at, zipf_norm, zipf_shares, zipf_stats)
from calc.params import load
from calc.questions import load_all


class SitesOverTime(unittest.TestCase):
    def test_curve_anchors(self):
        s0, K = 641, 216_700_000
        for mid in (12, 120, 600):
            for sh in (0.2, 1.0, 3.0):
                self.assertEqual(sites_at(0, s0, K, mid, sh), s0)
                self.assertAlmostEqual(sites_at(mid, s0, K, mid, sh) / (K / 2), 1.0, places=9)
                self.assertEqual(sites_at(CEILING, s0, K, mid, sh), K)
                self.assertAlmostEqual(sites_at(100 * mid, s0, K, mid, sh) / K, 1.0, places=6)

    def test_curve_is_monotone_and_bounded(self):
        s0, K = 641, 1_494_915_628
        for mid, sh in ((24, 0.2), (120, 1.0), (600, 3.0)):
            xs = [sites_at(t, s0, K, mid, sh) for t in range(0, 1201, 6)]
            self.assertTrue(all(b >= a for a, b in zip(xs, xs[1:])))
            self.assertTrue(all(s0 <= x <= K for x in xs))

    def test_faster_midpoint_means_bigger_map(self):
        s0, K = 641, 216_700_000
        self.assertGreater(sites_at(60, s0, K, 60, 1.0), sites_at(60, s0, K, 120, 1.0))
        self.assertGreater(sites_at(60, s0, K, 120, 1.0), sites_at(60, s0, K, 600, 1.0))

    def test_site_count_is_never_the_map_size(self):
        P = load()
        for k in ("market.sites", "flywheel.reachable_sites", "mapvalue.usd", "mapvalue.attempts_per_route"):
            self.assertNotIn(k, P)
        self.assertEqual(P.meta["map.ceiling_sites"]["cls"], "MEASURED")
        self.assertEqual(P.meta["map.midpoint_months"]["cls"], "UNMEASURED")
        self.assertEqual(P["map.growth"], "network")
        self.assertGreater(map_routes(P, 60), 10 * map_routes(P, 0))
        logistic = P.with_({"map.growth": "logistic"})
        self.assertGreater(map_routes(logistic, 60), 100 * map_routes(logistic, 0))
        self.assertEqual(map_peak(logistic), horizon(logistic))         # logistic: the last month is the largest


class RoutesAndPrize(unittest.TestCase):
    def test_routes_holders_and_k(self):
        P = load()
        for t in MAP_MONTHS + (CEILING,):
            R = map_sites(P, t) * P["map.routes_per_site"]
            self.assertAlmostEqual(map_routes(P, t), R)
            N = P["seats.honest_seats"] * (map_sites(P, t) / P["map.sites0"]) ** P["seats.holder_growth"]
            self.assertAlmostEqual(map_holders(P, t), N)
            self.assertAlmostEqual(routes_per_holder(P, t), 5 * R / N)
        self.assertEqual(round(map_routes(P, 0)), round(512 * 1.256))
        fixed = P.with_({"seats.holder_growth": 1.0})
        self.assertAlmostEqual(routes_per_holder(fixed, 60), routes_per_holder(fixed, 0))

    def test_prize_is_routes_times_measured_rebuild(self):
        P = load()
        self.assertEqual(route_rebuild(P, "scripted"), 0.00017)
        self.assertEqual(route_rebuild(P, "model"), 0.126)
        self.assertEqual(route_rebuild(P), route_rebuild(P, P["mapvalue.regime"]))
        for t in (0, 24, 60, CEILING):
            for r in ("scripted", "model"):
                self.assertAlmostEqual(map_prize(P, t, r), map_routes(P, t) * route_rebuild(P, r))
        self.assertAlmostEqual(map_prize(P, CEILING, "model") / map_prize(P, 0, "model"), 216_700_000 / 512)

    def test_network_growth_mode(self):
        P = load().with_({"map.growth": "network"})
        self.assertAlmostEqual(map_routes(P, 0), 512 * 1.256)
        r = [map_routes(P, t) for t in range(int(P["growth.horizon_months"]))]
        self.assertTrue(all(0 < x <= 216_700_000 * 1.256 for x in r))
        self.assertGreater(r[-1], r[0])

    def test_zipf_closed_form_matches_exact(self):
        n, s = 150_000, 0.9
        exact = sum(k ** -s for k in range(1, n + 1))
        self.assertAlmostEqual(zipf_norm(n, s) / exact, 1.0, places=7)
        sh = zipf_shares(n, s)
        frac, top, med = zipf_stats(n, s, 1000.0, 0.01)
        self.assertAlmostEqual(frac, sum(1 for x in sh if 1000.0 * x >= 0.01) / n, places=4)
        self.assertAlmostEqual(top / (1000.0 * sh[0]), 1.0, places=6)


class TimeQuestions(unittest.TestCase):
    def test_m1_and_r2_report_curves(self):
        qs = load_all()
        P = load()
        m1 = qs["M1"].fn(P)
        self.assertIn("ceiling", m1.table)
        self.assertIn("month 48", m1.table)
        r2 = qs["R2"].fn(P)
        k = dict(r2.numbers)["k = 5R/N, month 0 / month 6 / month 12 / month 24 / month 36 / month 48 / month 60 / "
                             "ceiling"].split(" / ")
        self.assertEqual(len(k), 8)
        self.assertTrue(r2.verdict.startswith(("holds", "breaks", "depends")))


if __name__ == "__main__":
    unittest.main()
