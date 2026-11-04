"""Retired rules stay out of the current questions (calc/retired.py, calc/historical.toml)."""
import unittest

from _path import ROOT  # noqa: F401  (puts the repo root on sys.path)
from calc import retired
from calc.params import is_retired, load
from calc.questions import load_all


class Retired(unittest.TestCase):
    def test_every_retired_id_is_a_question(self):
        R = load_all()
        self.assertEqual(sorted(set(retired.QUESTIONS) - set(R)), [])
        for qid, q in R.items():
            self.assertEqual(bool(q.retired), qid in retired.QUESTIONS, qid)

    def test_current_questions_declare_no_retired_parameter(self):
        P = load()
        for qid, q in load_all().items():
            if not q.retired:
                bad = [k for k in q.params if is_retired(P, k)]
                self.assertEqual(bad, [], f"{qid} declares retired parameters")

    def test_current_questions_run_without_historical_toml(self):
        """Every current question, and its margin, answers with calc/historical.toml left out: a read of a retired
        parameter raises ParamError (a KeyError)."""
        P = load(historical=False)
        for qid, q in load_all().items():
            if q.retired or q.slow:
                continue
            with self.subTest(qid):
                q.fn(P)
                if q.margin:
                    q.margin(P)

    def test_historical_parameters_are_marked_and_never_swept(self):
        from calc.params import sweepable
        P = load()
        hist = [k for k in P if is_retired(P, k)]
        self.assertGreater(len(hist), 0)
        self.assertEqual([k for k in sweepable(P) if k in hist], [])
        current = load(historical=False)
        self.assertEqual(sorted(set(P) - set(current)), sorted(hist))

    def test_pin_only_moves_a_current_default(self):
        P = load()
        self.assertEqual(P["flywheel.release_rule"], "none")
        self.assertEqual(retired.pin(P)["flywheel.release_rule"], "paid")
        Q = P.with_({"flywheel.release_rule": "schedule"})
        self.assertEqual(retired.pin(Q)["flywheel.release_rule"], "schedule")


if __name__ == "__main__":
    unittest.main()
