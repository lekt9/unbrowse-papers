import math
import subprocess
import sys
import unittest

from _path import ROOT
from calc.params import load
from calc.registry import load_all


class Questions(unittest.TestCase):
    def test_every_fast_question_answers(self):
        P, R = load(), load_all()
        need = {"Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7", "Q8", "Q9", "Q10", "Q11", "Q12", "Q13", "Q14",
                "X1", "X2", "X3", "X4", "F1", "F2", "F3", "F4", "F5", "F6", "R1", "H1", "H2", "B1", "D1"}
        self.assertTrue(need <= set(R))
        for qid, q in R.items():
            if q.slow:
                continue
            r = q.fn(P)
            self.assertTrue(r.answer and r.verdict, qid)
            self.assertTrue(r.verdict.split()[0] in ("holds", "breaks", "depends"), (qid, r.verdict))
            self.assertNotIn("\u2014", r.answer, qid)          # no em dashes

    def test_overrides_change_answers(self):
        P, R = load(), load_all()
        a = R["Q5"].fn(P).metric
        b = R["Q5"].fn(P.with_({"seats.seat_bond_usd": 50.0})).metric
        self.assertGreater(b, a)

    def test_cli(self):
        out = subprocess.run([sys.executable, "-I", str(ROOT / "calc"), "run", "--set", "fees.fee_usd=0.001", "Q6"],
                             capture_output=True, text=True, timeout=120)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("Verdict at defaults:", out.stdout)
        self.assertIn("$0.001", out.stdout)


if __name__ == "__main__":
    unittest.main()
