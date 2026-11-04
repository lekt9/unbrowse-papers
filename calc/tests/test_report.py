"""REPORT.md composition (calc/report.py): one question's block, the header, the verdicts table and group order."""
import datetime
import unittest

from _path import ROOT  # noqa: F401
from calc import report
from calc.params import load
from calc.questions import load_all
from calc.registry import Question, Result


class Block(unittest.TestCase):
    def test_q5_block_text_and_markdown(self):
        P, R = load(), load_all()
        q = R["Q5"]
        r = q.fn(P)
        text = report.block(q, r, P)
        self.assertTrue(text.startswith("Q5. 'If they attack, it gets harder as they drive UNB up'\n"))
        self.assertIn(f"- `seats.seat_bond_usd` = {P['seats.seat_bond_usd']} ({P.src['seats.seat_bond_usd']})", text)
        self.assertIn("Verdict at defaults: breaks", text)
        self.assertIn("  seats needed: ", text)
        md = report.block(q, r, P, md=True)
        self.assertTrue(md.startswith("### Q5. "))
        self.assertIn("| number | value |\n|---|---|", md)
        self.assertIn("**Verdict at defaults: breaks.**", md)

    def test_status_lines_name_the_input_to_settle(self):
        P = load()
        d = {"status": "UNDECIDED", "deps": [{"key": "pool.depth_usd"}], "swept": 3, "side": "breaks", "joint": None,
             "flips": [{"key": "pool.depth_usd", "flips": [{"at": 300_000.0, "from": "breaks", "to": "holds"}]}]}
        lines = report.status_lines(d, P, md=True)
        self.assertTrue(lines[0].startswith("**Status: UNDECIDED.** `pool.depth_usd`"))
        self.assertEqual(lines[1], "Unmeasured inputs it reads (3 swept): `pool.depth_usd`.")
        self.assertTrue(lines[2].startswith("Settle it first: "))
        self.assertEqual(report.status_lines(None, P), [])


class Header(unittest.TestCase):
    def test_header_fills_date_sha_and_fast(self):
        lines = report.header(fast=True)
        gen = next(l for l in lines if l.startswith("Generated "))
        self.assertIn(datetime.date.today().isoformat(), gen)
        self.assertIn("--fast (slow questions skipped)", gen)
        self.assertFalse(any("<<" in l for l in lines))
        self.assertNotIn("--fast", next(l for l in report.header(fast=False) if l.startswith("Generated ")))


class Render(unittest.TestCase):
    def test_groups_follow_group_titles_and_counts_add_up(self):
        P = load()
        R = {"A1": Question("A1", "chat", "first", "?", [], [], "m", "t", None),
             "B1": Question("B1", "map", "second", "?", [], [], "m", "t", None)}
        res = {"A1": Result("x", "holds"), "B1": Result("y", "breaks")}
        und = {"A1": {"status": "FIRM holds", "deps": [], "flips": [], "swept": 0, "side": "holds", "joint": None}}
        out = report.render(P, R, res, und)
        self.assertIn("1 FIRM holds of 1 questions swept.", out)
        self.assertIn("| A1 | first | holds | FIRM holds |  |", out)
        self.assertIn("| B1 | second | breaks | not swept (slow) |  |", out)
        titles = [report.CURRENT_TITLES.get(g, t) for g, t in report.GROUP_TITLES]
        self.assertLess(out.index("## " + titles[0]), out.index("## " + titles[2]))   # map section before chat
        self.assertLess(out.index("### B1. second"), out.index("### A1. first"))

    def test_historical_questions_are_listed_apart_and_not_counted(self):
        P = load()
        R = {"A1": Question("A1", "chat", "first", "?", [], [], "m", "t", None),
             "H1": Question("H1", "chat", "old", "?", [], [], "m", "t", None, retired="spec §51: no seats")}
        res = {"A1": Result("x", "holds"), "H1": Result("y", "breaks")}
        out = report.render(P, R, res, {})
        table = out[:out.index("## Historical questions")]
        self.assertIn("| A1 | first | holds |", table)
        self.assertNotIn("| H1 |", table)
        self.assertIn("| H1 | old | breaks | spec §51: no seats |", out)
        self.assertIn("At defaults, 0 of 1 current questions break and 1 hold", out)
        self.assertIn("**Historical.** retired by spec §51: no seats.", out)


if __name__ == "__main__":
    unittest.main()
