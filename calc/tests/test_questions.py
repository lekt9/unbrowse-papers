import math
import pathlib
import subprocess
import sys
import unittest

from _path import ROOT
from pinned import PINNED
from calc import questions
from calc.questions import (accelerate, analysis, bounty, chat, economy, flywheel, growth, map, market,  # noqa: F401
                            new, past, pos, proposals, psych, redteam, ring, scurve, stakebid, system, curation)
from calc.params import ParamError, load, parse_set
from calc.questions import load_all
from calc.registry import GROUPS, question


class Questions(unittest.TestCase):
    def test_every_fast_question_answers(self):
        P, R = load(), load_all()
        need = {"Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7", "Q8", "Q9", "Q10", "Q11", "Q12", "Q13", "Q14",
                "X1", "X2", "X3", "X4", "F1", "F2", "F3", "F4", "F5", "F6", "R1", "H1", "H2", "B1", "D1"}
        self.assertTrue(need <= set(R))
        fast = [qid for qid, q in R.items() if not q.slow]
        self.assertEqual(sorted(fast), sorted(PINNED))           # a new question gets a pinned row
        for qid in fast:
            r = R[qid].fn(P)
            self.assertTrue(r.answer and r.verdict, qid)
            self.assertTrue(r.verdict.split()[0] in ("holds", "breaks", "depends"), (qid, r.verdict))
            self.assertNotIn("\u2014", r.answer, qid)          # no em dashes
            metric, verdict = PINNED[qid]
            self.assertEqual(r.verdict, verdict, qid)
            if math.isnan(metric):
                self.assertTrue(math.isnan(r.metric), qid)
            elif math.isinf(metric):
                self.assertEqual(r.metric, metric, qid)
            else:
                self.assertAlmostEqual(r.metric, metric, delta=1e-9 * max(1.0, abs(metric)), msg=qid)

    def test_overrides_change_answers(self):
        P, R = load(), load_all()
        a = R["Q5"].fn(P).metric
        b = R["Q5"].fn(P.with_({"seats.seat_bond_usd": 50.0})).metric
        self.assertGreater(b, a)

    def test_metrics_move_the_way_the_model_says(self):
        P, R = load(), load_all()
        m = lambda qid, **kw: R[qid].fn(P.with_({k.replace("__", "."): v for k, v in kw.items()})).metric
        # Q6: a higher fee pays gas on more routes; Q8: a wider OTC spread makes reading keys cost the attacker more
        self.assertGreater(m("Q6", fees__fee_usd=0.05), m("Q6"))
        self.assertGreater(m("Q8", pos__otc_spread=0.2), m("Q8"))
        # Q9: more honest seat stake covers more of the stake the map needs
        self.assertGreater(m("Q9", pos__honest_stake_usd=500_000.0), m("Q9"))
        # S5: a lower failure cap leaves the copier paying a larger share of what the bodies cost
        self.assertGreater(m("S5", refund51__max_fail_rate=0.05), m("S5"))

    def test_each_module_owns_its_questions(self):
        mods = {"map": map, "ring": ring, "growth": growth, "chat": chat, "redteam": redteam, "market": market,
                "past": past, "new": new, "pos": pos, "analysis": analysis, "flywheel": flywheel,
                "proposals": proposals, "bounty": bounty, "economy": economy, "stakebid": stakebid, "psych": psych,
                "scurve": scurve, "accelerate": accelerate, "system": system, "curation": curation}
        self.assertEqual(set(mods), set(questions.MODULES))
        owner = {qid: q.fn.__module__.rsplit(".", 1)[1] for qid, q in load_all().items()}
        self.assertEqual(owner["Q5"], "chat")
        self.assertEqual(owner["E4"], "market")
        self.assertEqual(owner["P4"], "past")
        self.assertEqual(owner["X1"], "analysis")
        self.assertEqual(owner["D1"], "bounty")
        for name, mod in mods.items():
            self.assertTrue(any(o == name for o in owner.values()), name)    # every module registers something

    def test_every_question_module_is_listed(self):
        here = pathlib.Path(questions.__file__).parent
        found = {f.stem for f in here.glob("*.py") if not f.stem.startswith("_")}
        self.assertEqual(found, set(questions.MODULES))

    def test_registry_order_is_report_order(self):
        ids = list(load_all())
        self.assertEqual(ids[:3], ["M1", "R1", "R2"])
        self.assertEqual(ids[ids.index("D1") + 1:ids.index("D1") + 3], ["V1", "V2"])
        self.assertEqual(ids[-1], "V25")
        self.assertEqual(len(ids), 92)
        self.assertTrue({q.group for q in load_all().values()} <= set(GROUPS))

    def test_question_rejects_unknown_group_and_duplicate_id(self):
        with self.assertRaises(ValueError):
            question("ZZ1", "nonsense", "t", "t", [], "m", "t")
        load_all()
        with self.assertRaises(ValueError):
            question("Q5", "chat", "t", "t", [], "m", "t")(lambda P: None)

    def test_unknown_parameter_is_a_param_error(self):
        P = load()
        with self.assertRaises(ParamError):
            P.with_({"fees.no_such_key": 1})
        with self.assertRaises(ParamError):
            P.but(fees__no_such_key=1)
        with self.assertRaises(ParamError):
            parse_set(P, ["pool.depth_usd=lots"])
        self.assertEqual(parse_set(P, ["pool.depth_usd=10_000"])["pool.depth_usd"], 10_000)
        self.assertEqual(P.but(pool__depth_usd=5.0)["pool.depth_usd"], 5.0)

    def test_cli_reports_bad_input_without_a_traceback(self):
        out = subprocess.run([sys.executable, "-I", str(ROOT / "calc"), "run", "--set", "fees.nope=1", "Q6"],
                             capture_output=True, text=True, timeout=120)
        self.assertEqual(out.returncode, 2)
        self.assertIn("unknown parameter 'fees.nope'", out.stderr)
        self.assertNotIn("Traceback", out.stderr)
        out = subprocess.run([sys.executable, "-I", str(ROOT / "calc"), "ask", "Q999"], capture_output=True, text=True,
                             timeout=120)
        self.assertEqual(out.returncode, 1)
        self.assertIn("unknown question", out.stderr)

    def test_cli(self):
        out = subprocess.run([sys.executable, "-I", str(ROOT / "calc"), "run", "--set", "fees.fee_usd=0.001", "Q6"],
                             capture_output=True, text=True, timeout=120)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("Verdict at defaults:", out.stdout)
        self.assertIn("$0.001", out.stdout)


if __name__ == "__main__":
    unittest.main()
