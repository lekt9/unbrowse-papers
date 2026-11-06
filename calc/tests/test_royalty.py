"""The route token, coupled (calc/royalty.py, V26): the token with nobody buying units is today's model exactly; under
protections no entry with units is delisted; a month's contributor money is never more than the contributor share of
what was paid plus what listers sold; and the bins hold every site of the indexable web and all of agents' calls."""
import math
import unittest

from _path import ROOT  # noqa: F401
from calc import royalty as R
from calc import system as SY
from calc.economy import K
from calc.headline import zipf_mass
from calc.params import load

MONTHS = 30


class Royalty(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.P = load().with_(SY.ACCEL)
        cls.paths = {label: R.run(cls.P.with_(o), months=MONTHS) for label, o in R.SCENARIOS}

    def test_no_buyers_is_todays_model(self):
        a, b = self.paths["today's model (no units)"], self.paths["token, no protections, no buyers"]
        for x, y in zip(a, b):
            self.assertAlmostEqual(x["coverage"], y["coverage"], places=12)
            self.assertAlmostEqual(x["paid"], y["paid"], places=6)
            self.assertEqual(y["lister_sales"], 0.0)
            self.assertEqual(y["rugs"] + y["variants"], 0.0)

    def test_protections_stop_delisting_but_not_variants(self):
        prot, open_ = self.paths["token, protections"], self.paths["token, no protections"]
        self.assertEqual(sum(p["rugs"] for p in prot), 0.0, "no entry with units is delisted under protections")
        self.assertGreater(sum(p["variants"] for p in prot), 0.0, "a dishonest lister can still list a variant")
        self.assertGreater(sum(p["rugs"] for p in open_), 0.0)
        self.assertEqual(sum(p["variants"] for p in open_), 0.0)

    def test_contributor_money_is_within_what_was_paid_and_sold(self):
        fc = K["fees.contributor"]
        for label, path in self.paths.items():
            sales0 = 0.0
            for p in path:
                sales = p["lister_sales"] - sales0
                sales0 = p["lister_sales"]
                money = p["lister_cash"] - sales + p["holder_cash"] + p["withheld"]
                self.assertLessEqual(money, p["paid"] * fc * (1 + 1e-9) + 1e-9, (label, p["month"]))

    def test_current_mode_has_no_units(self):
        for p in self.paths["today's model (no units)"]:
            self.assertEqual(p["units_sites"], 0.0)
            self.assertEqual(p["inv_cost"], 0.0)

    def test_bins_hold_the_whole_web_and_every_call(self):
        P = self.P
        reach, zs, nb = P["map.ceiling_sites"], P["flywheel.web_zipf_s"], int(P["royalty.bins"])
        edges = [0.0] + [reach ** (i / nb) for i in range(1, nb + 1)]
        self.assertAlmostEqual(edges[-1], reach, delta=reach * 1e-9)
        ZK = zipf_mass(reach, zs)
        mass = sum((zipf_mass(edges[i + 1], zs) - zipf_mass(edges[i], zs)) / ZK for i in range(nb))
        self.assertAlmostEqual(mass, 1.0, places=9)
        for p in self.paths["token, protections"]:
            self.assertGreaterEqual(p["coverage"], 0.0)
            self.assertLessEqual(p["coverage"], 1.0)

    def test_every_paid_purchase_is_counted(self):
        for p in self.paths["token, protections"]:
            if p["purchases"] > 0:
                self.assertLessEqual(p["paid"], p["purchases"] * self.P["fees.fee_usd"] * (1 + 1e-9))
                self.assertTrue(math.isfinite(p["price"]) and p["price"] > 0)


if __name__ == "__main__":
    unittest.main()
