"""The missed-anything pass (calc/missed.py): flip points, the split x fee x depth sweep, and the paper-claims table."""
import unittest

from _path import ROOT  # noqa: F401  (puts the repo root on sys.path)
from calc import missed
from calc.params import load
from calc.registry import Question, Result


def depth_question(threshold=300_000.0):
    """Holds when the pool is deeper than `threshold` dollars; one knob over the pool depth."""
    return Question("T1", "map", "Deep pool", "Is the pool deep enough?", ["pool.depth_usd"], [], "depth", "> threshold",
                    lambda P: Result("a", "holds"), lambda P: P["pool.depth_usd"] - threshold,
                    [("pool.depth_usd", 10_000, 10_000_000)])


class Flips(unittest.TestCase):
    def test_flip_point_is_bisected_to_the_threshold(self):
        P = load()
        rows = missed.flips({"T1": depth_question()}, P)
        self.assertEqual(len(rows), 1)
        r = rows[0]
        self.assertEqual((r["q"], r["knob"], r["holds"]), ("T1", "pool.depth_usd", "above"))
        self.assertAlmostEqual(r["flip"], 300_000, delta=1.0)
        self.assertFalse(r["default_holds"])                  # default depth $100k is below the threshold

    def test_no_flip_inside_the_range(self):
        rows = missed.flips({"T1": depth_question(threshold=1.0)}, load())
        self.assertEqual(rows, [])

    def test_a_question_without_margin_or_marked_slow_is_not_swept(self):
        q = depth_question()
        q.slow = True
        self.assertEqual(missed.flips({"T1": q}, load()), [])


class Sweep(unittest.TestCase):
    def test_depth_alone_flips_it(self):
        found = missed.sweep({"T1": depth_question()}, load())
        self.assertEqual(len(found), 1)
        f = found[0]
        n_split, n_fee = len(missed.SWEEP["fees.split"]), len(missed.SWEEP["fees.fee_usd"])
        self.assertEqual(f["n"], n_split * n_fee)             # every split and fee at the $1M depth flips it
        self.assertEqual(f["of"], n_split * n_fee * len(missed.SWEEP["pool.depth_usd"]))
        self.assertEqual(f["keys"], ["pool.depth_usd"])
        self.assertEqual(f["examples"][0]["pool.depth_usd"], 1_000_000)


class Claims(unittest.TestCase):
    def test_claims_read_cite_and_values_not_prose(self):
        s2 = Result("A first sentence. Something else entirely.", "breaks", cite="Self-paid records cost $1.")
        r1 = Result("answer", "breaks", numbers=[("ERC-8004 agentId", "sequential", "agent_id"),
                                                  ("registrations", "7", "registrations"), ("cost", "$9", "grind_cost"),
                                                  ("ratio", "1 / 2", "grind_per_rebuild")])
        claims = {c["q"]: c for c in missed.paper_claims({"S2": s2, "R1": r1})}
        self.assertEqual(claims["S2, N1"]["calc"], "Self-paid records cost $1.")
        self.assertIn("ERC-8004 agentId is sequential", claims["R1"]["calc"])
        self.assertIn("7 registrations, $9 with paid writes (1 / 2x", claims["R1"]["calc"])

    def test_changed_rows_come_from_results(self):
        r = Result("a", "holds", changed=[("S1 network", "$1", "$100")])
        self.assertEqual(missed.changed({"S1": r}), [("S1", "S1 network", "$1", "$100")])

    def test_pos_lines_fill_from_values(self):
        q11 = Result("a", "breaks", numbers=[("company blocks", "12.0%", "company_m24"), ("founder", "3.0%", "founder_m24")])
        lines = missed.pos_missed({"Q11": q11})
        self.assertTrue(any("on 12.0% of routes at month 24" in line and "hands 3.0% to the founder" in line
                            for line in lines))
        self.assertFalse(any(line in ("{q11}", "{gg}") for line in lines))

    def test_render_has_every_section(self):
        out = missed.render({"T1": depth_question()}, load(), {"T1": Result("a", "holds")})
        for head in ("## Missed-anything pass", "### (a)", "### (b)", "### (c)", "### (d)"):
            self.assertIn(head, out)
        self.assertIn("| T1 Deep pool | `pool.depth_usd` |", out)


if __name__ == "__main__":
    unittest.main()
