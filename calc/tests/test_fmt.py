"""Number formatting (calc/fmt.py): the one format every question, the report and INPUTS.md use."""
import math
import unittest

from _path import ROOT  # noqa: F401
from calc.fmt import num, pct, short, table, usd


class Formats(unittest.TestCase):
    def test_usd(self):
        self.assertEqual(usd(1234.5), "$1,234")             # whole dollars from $1,000 up (banker's rounding of .5)
        self.assertEqual(usd(12.345), "$12.35")
        self.assertEqual(usd(0), "$0.00")
        self.assertEqual(usd(0.00017), "$0.00017")           # significant digits under a cent
        self.assertEqual(usd(None), "n/a")
        self.assertEqual(usd(math.nan), "n/a")
        self.assertEqual(usd(math.inf), "unbounded (drains the pool)")

    def test_pct_num_short(self):
        self.assertEqual(pct(0.256), "26%")
        self.assertEqual(pct(0.256, 1), "25.6%")
        self.assertEqual(pct(math.inf), "n/a")
        self.assertEqual(num(1234567.891, 1), "1,234,567.9")
        self.assertEqual(num(math.inf), "inf")
        self.assertEqual(short(216_700_000), "216,700,000")
        self.assertEqual(short(0.000171), "0.000171")
        self.assertEqual(short(1500.4), "1,500")
        self.assertEqual(short(True), "True")
        self.assertEqual(short("network"), "network")
        self.assertEqual(short(0.0), "0")

    def test_table(self):
        self.assertEqual(table(["a", "b"], [(1, "x"), (2, "y")]), "| a | b |\n|---|---|\n| 1 | x |\n| 2 | y |")


if __name__ == "__main__":
    unittest.main()
