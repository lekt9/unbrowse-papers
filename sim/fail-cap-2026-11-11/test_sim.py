"""fail-cap sim.py: the cap rules match the spec and the Lean bound, and the attack results follow from them."""
import unittest

import sim

X = sim.Inputs(rho=0.25, floor_lines=20, website=0.3, burn=0.05, contributor=0.65, smallest_unit=0.000001,
               write_usd=0.006, lines_per_claim=10_000, register_usd=0.006)


class Rules(unittest.TestCase):
    def test_fresh_payer_fails_free_five_times_never_six(self):
        # Lean `UnbLaunch.fresh_payer_free_failures`: at 25% and 20 lines, 5 free failures and never a 6th.
        self.assertTrue(sim.free_lines(0.25, 20, 0, 5))
        self.assertFalse(sim.free_lines(0.25, 20, 0, 6))
        self.assertTrue(sim.free_usd_others(0.25, 20, 5, 1e9, 0.0))
        self.assertFalse(sim.free_usd_others(0.25, 20, 6, 1.0, 0.0))

    def test_usd_rule_needs_four_dollars_paid_per_free_dollar(self):
        self.assertTrue(sim.free_usd_others(0.25, 20, 100, 1.0, 4.0))
        self.assertFalse(sim.free_usd_others(0.25, 20, 100, 1.01, 4.0))


class Attacks(unittest.TestCase):
    def test_padding_breaks_the_line_cap(self):
        for s in ("self-pad", "pad-3p", "pad-own"):
            self.assertGreater(sim.attack("lines", s, X, 0.01, 1000)["avoided"], 0.99, s)

    def test_usd_rule_reduces_one_identity_padding_to_shading(self):
        shade = sim.attack("usd-others", "shade", X, 0.01, 1000)["avoided"]
        self.assertAlmostEqual(shade, 0.25 / 1.25, delta=0.002)       # rho / (1 + rho)
        for s in ("self-pad", "pad-3p"):
            self.assertAlmostEqual(sim.attack("usd-others", s, X, 0.01, 1000)["avoided"], shade, places=9)

    def test_own_domain_collusion_keeps_one_minus_burn_over_rho(self):
        a = sim.attack("usd-others", "pad-own", X, 1.0, 1000)["avoided"]
        self.assertAlmostEqual(a, 1 - 0.05 / 0.25, delta=0.005)

    def test_mixed_prices(self):
        self.assertGreater(sim.mixed_prices("lines", X, 0.001, 1.0, 0.2, 1000)["avoided"], 0.99)
        self.assertLess(sim.mixed_prices("usd-others", X, 0.001, 1.0, 0.2, 1000)["avoided"], 0.21)

    def test_sybil_is_the_same_under_both_rules(self):
        for p in (0.01, 1.0):
            self.assertEqual(sim.attack("lines", "sybil", X, p, 1000), sim.attack("usd-others", "sybil", X, p, 1000))


class Honest(unittest.TestCase):
    def test_seeded_and_bounded(self):
        a = sim.honest("usd-others", X, 50, 0.1, 1.5, 0.01, seed=7)
        self.assertEqual(a, sim.honest("usd-others", X, 50, 0.1, 1.5, 0.01, seed=7))
        self.assertTrue(0.0 <= a["charged_share"] <= 1.0)

    def test_no_breaks_no_charge(self):
        for rule in ("lines", "usd-others"):
            self.assertEqual(sim.honest(rule, X, 200, 0.0, 1.5, 0.01, seed=1)["charged_usd"], 0.0)


if __name__ == "__main__":
    unittest.main()
