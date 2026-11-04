"""Memoised flywheel runs and the crash response (calc/models/flywheel.py), as F1-F6 use them."""
import unittest

from _path import ROOT  # noqa: F401
from calc.models.flywheel import central, clear_cache, crash_response, flywheel_run
from calc.params import load
from calc.retired import pin
from calc.questions import flywheel as fw_questions


class Runs(unittest.TestCase):
    def test_memo_returns_the_same_run_until_cleared(self):
        P = central(load())
        a = flywheel_run(P)
        self.assertIs(flywheel_run(P), a)
        clear_cache()
        b = flywheel_run(P)
        self.assertIsNot(b, a)
        self.assertEqual(b["ratio"], a["ratio"])
        self.assertEqual(len(a["month"]), P["flywheel.months"])

    def test_central_turns_noise_off(self):
        self.assertEqual(central(load())["flywheel.noise_vol"], 0.0)
        self.assertNotEqual(load()["flywheel.noise_vol"], 0.0)


class Crash(unittest.TestCase):
    def test_permanent_rerating_in_month_12(self):
        d = crash_response(pin(load()), 12, "permanent")     # F3 is historical: earned release
        self.assertEqual(d["rec_r"], 1)
        self.assertIsNone(d["rec_c"])                   # contributors never get back to 90% of the path
        self.assertFalse(d["stall"])
        self.assertAlmostEqual(d["lost_c"], 0.11085953187913111, places=9)
        self.assertLess(d["x"]["price"][12], d["base"]["price"][12])

    def test_f3_reads_the_same_crash_response(self):
        r = fw_questions.crash_recovery(pin(load()))
        self.assertTrue(r.verdict.startswith(("holds", "breaks", "depends")))
        self.assertEqual(r.values["worst_month"], r.numbers[0][1])


if __name__ == "__main__":
    unittest.main()
