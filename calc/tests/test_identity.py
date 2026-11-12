"""Cost of one more identity (calc/models/identity.py) by the record a seat needs."""
import unittest

from _path import ROOT  # noqa: F401
from calc.models.identity import id_cost
from calc.params import load


class IdCost(unittest.TestCase):
    def test_by_record_kind(self):
        P = load()
        carry = P["pledge.deposit_usd"] * P["identity.capital_apr"] * 30 / 365          # the deposit held 30 days
        self.assertAlmostEqual(id_cost(P), carry)                                        # sponsored write, no record
        self.assertAlmostEqual(id_cost(P, "refund", self_paid=True, sponsored=False), P["gas.write_usd"] + carry)
        paid = P["refund51.min_lines"] * P["fees.fee_usd"]                                 # 20 lines paid to others
        self.assertAlmostEqual(id_cost(P, "refund", self_paid=False, sponsored=False),
                               P["gas.write_usd"] + paid + carry)
        self.assertAlmostEqual(id_cost(P, "personhood"), P["identity.personhood_usd"] + carry)

    def test_deposit_override_and_hold(self):
        P = load()
        self.assertAlmostEqual(id_cost(P, deposit=0.0), 0.0)
        self.assertAlmostEqual(id_cost(P, hold_days=60), 2 * id_cost(P))


if __name__ == "__main__":
    unittest.main()
