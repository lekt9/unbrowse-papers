"""Two-sided growth model (G1) and the per-seat fee as the map grows (G2): an exponential early phase at the
comparables' rate, the indexable-web ceiling respected, and attack cost / prize >= 1.5 at every map size in both regimes."""
import math
import unittest

from _path import ROOT  # noqa: F401
from calc import growth
from calc.headline import (CEILING, REGIMES, doubling_months, fee_ratio, loop_doubling, map_routes, network_path, seat_fee,
                           zipf_mass, zipf_rank)
from calc.params import load
from calc.questions import load_all
from calc.questions.ring import ring_attack


class Comparables(unittest.TestCase):
    def test_doubling_times_from_sourced_pairs(self):
        rows = {n: (e, l) for n, e, l, _ in growth.comparable_rows()}
        self.assertAlmostEqual(rows["English Wikipedia articles"][0], 11.23, places=2)
        self.assertAlmostEqual(rows["OpenStreetMap nodes"][0], 14.46, places=2)
        self.assertAlmostEqual(growth.COMPARABLE_MEDIAN, (rows["English Wikipedia articles"][0]
                                                          + rows["OpenStreetMap nodes"][0]) / 2)
        for n, (e, l) in rows.items():
            self.assertLess(e, l, n)          # every comparable slowed with age: exponential, then bending
        self.assertTrue(all(s for *_, s in growth.comparable_rows()))

    def test_dau_fit_reproduces_the_recorded_numbers(self):
        td, lo, hi, n = growth.dau_fit()
        self.assertEqual(n, 14)
        self.assertAlmostEqual(td, 0.83, places=2)
        self.assertLess(lo, td)
        self.assertLess(td, hi)


class Model(unittest.TestCase):
    def test_zipf_rank_inverts_zipf_mass(self):
        for s in (0.6, 0.9, 1.0, 1.2):
            for k in (1.0, 37.0, 5e4, 2e8):
                z = zipf_mass(k, s)
                self.assertAlmostEqual(zipf_rank(z, s) / k, 1.0, places=6)

    def test_month_zero_is_the_measured_state(self):
        P = load()
        p = network_path(P)
        self.assertAlmostEqual(p["routes"][0], P["map.sites0"] * P["map.routes_per_site"])
        self.assertEqual(p["agents"][0], P["growth.agents0"])
        self.assertAlmostEqual(p["coverage"][0], P["growth.coverage0"], places=6)
        self.assertEqual(len(p["routes"]), P["growth.horizon_months"])

    def test_exponential_early_phase_at_the_comparables_rate(self):
        P = load()
        c = growth.churn_for_doubling(P)
        self.assertIsNotNone(c)
        self.assertTrue(0.3 < c < 0.6, c)       # month-1 retention 40-70%, far above the measured 8%
        r = network_path(P.with_({"growth.churn_month": c}))["routes"]
        self.assertAlmostEqual(doubling_months(r, 12, 36), growth.COMPARABLE_MEDIAN, delta=0.05)
        d1, d2 = doubling_months(r, 12, 24), doubling_months(r, 24, 36)
        self.assertTrue(0 < d1 < math.inf and 0 < d2 < math.inf)
        self.assertLess(abs(d1 - d2) / min(d1, d2), 0.5)      # near-constant doubling time: exponential, not linear
        self.assertGreater(r[60], 50 * r[0])
        self.assertTrue(all(b > a for a, b in zip(r[6:60], r[7:61])))

    def test_lower_churn_grows_faster(self):
        P = load()
        tds = [doubling_months(network_path(P.with_({"growth.churn_month": c}))["routes"], 12, 36)
               for c in (0.2, 0.42, 0.6, 0.92)]
        self.assertEqual(tds, sorted(tds))
        lds = [loop_doubling(P.with_({"growth.churn_month": c})) for c in (0.2, 0.42, 0.6, 0.92)]
        self.assertEqual(lds, sorted(lds))

    def test_measured_loop_stalls_where_breakage_wins(self):
        P = load()
        r = network_path(P)["routes"]
        self.assertGreater(doubling_months(r, 12, 36), growth.COMPARABLE_MEDIAN)
        self.assertLess(max(r), 1e-3 * P["map.ceiling_sites"] * P["map.routes_per_site"])
        self.assertLess(loop_doubling(P), math.inf)

    def test_ceiling_is_never_exceeded(self):
        P = load()
        hot = {"growth.churn_month": 0.05, "flywheel.route_decay": 0.01, "flywheel.agent_market": 10_000_000,
               "map.ceiling_sites": 33_900_000, "flywheel.routes_per_contributor_month": 73_400.0,
               "flywheel.contributor_pool": 1_000_000, "growth.referral_month": 0.043}
        q = P.with_(hot)
        p = network_path(q)
        cap = q["map.ceiling_sites"] * q["map.routes_per_site"]
        self.assertTrue(all(0 < x <= cap * (1 + 1e-12) for x in p["routes"]))
        self.assertTrue(all(0 <= a <= q["flywheel.agent_market"] for a in p["agents"]))
        self.assertTrue(all(0 <= d <= 1 for d in p["coverage"]))
        self.assertGreater(max(p["routes"]), 0.5 * cap)      # an aggressive corner does reach the web, and stops there

    def test_loop_range_brackets_the_default(self):
        P = load()
        fast, slow = growth.loop_range(P)
        self.assertLessEqual(fast, loop_doubling(P))
        self.assertLessEqual(loop_doubling(P), slow)

    def test_loop_doubling_matches_the_simulated_loop(self):
        # Agents' loop alone (no contributors, no breakage): routes + R0 (1 - phi) / phi compound at ln 2 / loop doubling
        P = load().with_({"market.contributors": 1.0, "flywheel.organic_contributors": 0.0, "flywheel.route_decay": 0.0})
        p = network_path(P)
        shift = p["routes"][0] * (1 - P["growth.discovery_share"]) / P["growth.discovery_share"]
        sim = doubling_months([r + shift for r in p["routes"]], 24, 120)
        self.assertEqual(max(p["added"]), 0.0)
        self.assertAlmostEqual(sim / loop_doubling(P), 1.0, delta=0.1)


class SeatFee(unittest.TestCase):
    def test_least_fee_values(self):
        P = load()
        self.assertEqual(seat_fee(P, "scripted"), 0.0)          # gas alone: 3 x $0.006 >= 1.5 x $0.00017
        self.assertAlmostEqual(seat_fee(P, "model"), 0.057)     # ceil(1.5 x 126,000 / 3) - 6,000 micro-dollars
        self.assertEqual(fee_ratio(P, "model"), 1.5)
        self.assertGreater(fee_ratio(P, "scripted"), 100)
        self.assertEqual(fee_ratio(P.with_({"seats.fee_rule": "none"}), "model"), 0.0)

    def test_least_fee_is_tight(self):
        # minFee_meets and minFee_least (formal/UnbDesign.lean): t x (fee + gas) >= 1.5 x rebuild, one micro-dollar less misses
        P = load()
        for reb in (0.00017, 0.001, 0.0333, 0.126, 0.38, 5.0):
            q = P.with_({"mapvalue.rebuild_model_usd": reb})
            f = round(seat_fee(q, "model") * 1e6) + round(q["gas.write_usd"] * 1e6)
            target = math.ceil(1.5 * reb * 1e6 - 1e-6)
            self.assertGreaterEqual(3 * f, target, reb)
            if seat_fee(q, "model") > 0:
                self.assertLess(3 * (f - 1), target, reb)

    def test_attack_cost_over_prize_at_least_1_5_at_every_map_size(self):
        P = load()
        for q in (P, growth.comparable_scenario(P)):
            for regime in REGIMES:
                for t in list(range(int(q["growth.horizon_months"]))) + [CEILING]:
                    self.assertGreaterEqual(ring_attack(q, t, regime)["ratio"], 1.5, (t, regime))

    def test_without_the_fee_the_model_driven_map_is_unprotected(self):
        P = load().with_({"seats.fee_rule": "none"})
        self.assertLess(ring_attack(P, 0, "model")["ratio"], 1.5)
        self.assertLess(ring_attack(P, CEILING, "scripted")["ratio"], 1.5)

    def test_g1_g2_questions(self):
        qs = load_all()
        P = load()
        g1 = qs["G1"].fn(P)
        self.assertTrue(g1.verdict.startswith("breaks"))
        self.assertIn("npm packages", g1.table)
        g2 = qs["G2"].fn(P)
        self.assertTrue(g2.verdict.startswith("holds"))
        self.assertGreaterEqual(qs["G2"].margin(P), 0)
        self.assertIn("ceiling", g2.table)
        self.assertGreater(map_routes(P, CEILING), map_routes(P, 1199))


if __name__ == "__main__":
    unittest.main()
