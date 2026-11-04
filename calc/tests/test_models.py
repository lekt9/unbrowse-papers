import math
import random
import unittest

from _path import ROOT  # noqa: F401
from calc.headline import (SPLITS, capture_fraction, cp_cost_to_buy_value, cp_round_trip, pledge_path, price_path,
                           refund_padding)
from calc.headline import (coc_pfc, committee_capture, exit_loss, hypergeom_capture, min_seat_stake, read_share,
                           stake_for_capture)
from calc.legacy import capture_mc
from calc.models.pos import earned_release
from calc.models.bounty import bounty_chain, bounty_release, bounty_window
from calc.models.fees import self_pay_loss
from calc.models.pool import Pool
from calc.models.treasury import vested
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


class PosSeats(unittest.TestCase):
    def test_three_of_five_is_symmetric(self):
        self.assertAlmostEqual(committee_capture(0.5), 0.5)
        self.assertAlmostEqual(stake_for_capture(1e5, 0.5), 1e5, delta=1)

    def test_hypergeometric_tends_to_binomial(self):
        self.assertAlmostEqual(hypergeom_capture(3000, 10000), committee_capture(0.3), places=3)

    def test_exit_loss_is_carry_without_fees(self):
        self.assertAlmostEqual(exit_loss(1000, 1e6, 0.0, 0.1, 365, 0.1), 100.0, places=6)

    def test_min_stake_grows_with_map_value(self):
        a = min_seat_stake(1e4, 1.5, 1e5, 0.005, 0.1, 67, 0.1, "version", 30)
        b = min_seat_stake(1e5, 1.5, 1e5, 0.005, 0.1, 67, 0.1, "version", 30)
        self.assertGreater(b, a)
        self.assertGreaterEqual(coc_pfc(b, 1e5, 1e5, 0.005, 0.1, 67, 0.1, "version", 30).ratio, 1.5 - 1e-6)

    def test_earned_release_never_exceeds_budget(self):
        P = load()
        for paid in (0, 200, 2e6):
            r, b = earned_release(P, paid, 0)
            self.assertLessEqual(r, b)

    def test_epoch_resampling_reads_more(self):
        q = committee_capture(0.2)
        self.assertGreater(read_share(q, "epoch", 30), read_share(q, "version", 30))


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


class Bounty(unittest.TestCase):
    """Spec §80, adopted 2 Nov 2026; mirrors formal/UnbEconomy.lean §12."""
    def test_release_conserves_and_self_dealing_loses(self):
        P = load()
        b, u, p = P["bounty.builder_share"], P["bounty.burn"], P["bounty.platform"]
        rng = random.Random(80)
        for _ in range(2000):
            x = rng.randrange(20, 10**9)
            r = bounty_release(x, b, u, p)
            self.assertEqual(r["builder_net"] + r["burn"] + r["platform"] + r["left"], x)
            self.assertLess(r["builder_net"] + r["left"], x)              # bounty_self_dealing_strict
            self.assertLess(r["builder_net"] + r["left"] + r["platform"], x)

    def test_chain_conserves_and_only_silence_burns(self):
        rows = bounty_chain(20_000, 0.5, 0.05, 0.05, 4)
        out = sum(c["builder_net"] + c["burn"] + c["platform"] for c in rows) + rows[-1]["left"]
        self.assertEqual(out, 20_000)                                     # bounty_rerelease_conserves
        self.assertEqual([c["builder_net"] for c in rows], [8000, 4000, 2000, 1000])
        self.assertEqual((bounty_window(5, "silence"), bounty_window(5, "decline"), bounty_window(5, "verify")), (5, 0, 0))


if __name__ == "__main__":
    unittest.main()


class Proposals27Oct(unittest.TestCase):
    """H1, H2, B1 (27 Oct 2026 proposals on Draft 58)."""

    def test_holder_split_keeps_wash_bound(self):
        from calc.models.fees import self_pay_loss as spl
        for own in ((False, False), (True, False), (True, True)):
            self.assertGreaterEqual(spl("55/30/5/5/5", *own), 0.10 - 1e-12)
        self.assertAlmostEqual(spl("55/30/5/5/5", True, True, True), 0.05)          # burn always lost
        self.assertAlmostEqual(spl("55/30/5/5/5", True, False), spl("60/30/5/5", True, False) + 0.05)
        self.assertLess(spl("60/30/5/5+5h", True, True, True), 0.05)                # burn on the fee only

    def test_adopted_split_is_default(self):
        # spec §47.2 (27 Oct 2026): 55/30/5/5/5 adopted; Lean wash_route_only / wash_own_site / wash_own_site_holders /
        # wash_own_everything give 45 / 15 / 10 / 5%, wash_real_site 35% (40% without the holders); failed_line_pays_holders 5%
        from calc.headline import SPLITS
        from calc.models.fees import self_pay_loss as spl
        from calc.params import load
        P = load()
        self.assertEqual(P["fees.split"], "55/30/5/5/5")
        self.assertIn("60/30/5/5", P.meta["fees.split"]["alts"])
        self.assertEqual(SPLITS[P["fees.split"]], (0.55, 0.30, 0.05, 0.05, 0.05))
        sp = P["fees.split"]
        self.assertAlmostEqual(spl(sp, False, False), 0.45)
        self.assertAlmostEqual(spl(sp, True, False), 0.15)
        self.assertAlmostEqual(spl(sp, True, True), 0.10)
        self.assertAlmostEqual(spl(sp, True, True, True), 0.05)
        self.assertAlmostEqual(spl(sp, False, True, True), 0.35)
        self.assertAlmostEqual(spl(sp, False, False, True), 0.40)
        self.assertAlmostEqual(SPLITS[sp][2], 0.05)                                 # failed line with the right pays holders 5%

    def test_capacity_ramp_matches_spec(self):
        # spec §33.2: about $8 / $73 / $619 a day at days 30 / 60 / 90 for a wallet always at its cap
        from calc.models.capacity import capacity_ramp
        r = capacity_ramp(90)
        self.assertAlmostEqual(r[60], 73.1, delta=0.1)
        self.assertAlmostEqual(r[90], 618.7, delta=0.1)

    def test_bond_wave_matches_spec(self):
        # spec §33.3: +1,000 joins in a day, next day's price about $73
        from calc.models.capacity import bond_price_path
        self.assertAlmostEqual(bond_price_path(3, wave_day=0, wave=1000)[0], 72.5)
        self.assertAlmostEqual(bond_price_path(10)[-1], 10.0)

    def test_capacity_scale(self):
        from calc.models.capacity import capacity_path
        crash = price_path("crash")
        self.assertEqual(capacity_path(crash, 2.0, "none")["lost_usd"], 0.0)
        self.assertEqual(capacity_path(crash, 2.0, "earned")["lost_usd"], 0.0)       # $2 base unscaled
        w = capacity_path(crash, 2.0, "whole")
        self.assertGreater(w["lost_usd"], 0.0)
        self.assertEqual(capacity_path(price_path("pump"), 2.0, "whole")["lost_usd"], 0.0)
