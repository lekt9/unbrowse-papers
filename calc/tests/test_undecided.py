"""The UNDECIDED pass and the input audit."""
import re
import unittest

from _path import ROOT
from calc import inputs, undecided
from calc.params import CLASSES, load, sweepable
from calc.registry import Question, Result


def _q(margin):
    return Question("T", "test", "t", "t", [], [], "m", "t", lambda P: Result("a", "holds"), margin)


class Pass(unittest.TestCase):
    def test_flip_found_and_bisected(self):
        P = load()
        q = _q(lambda P: P["pool.depth_usd"] - 300_000)          # breaks below $300k
        base = undecided.evaluate(q, P)
        r = undecided.sweep_one(q, P, "pool.depth_usd", sweepable(P)["pool.depth_usd"], base)
        self.assertEqual(len(r["flips"]), 1)
        self.assertAlmostEqual(r["flips"][0]["at"], 300_000, delta=1.0)
        d = {"side": undecided.side(base), "flips": [r], "deps": [r], "joint": None}
        self.assertEqual(undecided.status(d, P), "UNDECIDED")

    def test_independent_input_is_not_a_dependency(self):
        P = load()
        q = _q(lambda P: P["pool.depth_usd"] - 300_000)
        base = undecided.evaluate(q, P)
        self.assertIsNone(undecided.sweep_one(q, P, "market.zipf_s", sweepable(P)["market.zipf_s"], base))

    def test_moves_without_flip_is_firm(self):
        P = load()
        q = _q(lambda P: P["pool.depth_usd"] + 1)                # always holds
        base = undecided.evaluate(q, P)
        r = undecided.sweep_one(q, P, "pool.depth_usd", sweepable(P)["pool.depth_usd"], base)
        self.assertEqual(r["flips"], [])
        d = {"side": "holds", "flips": [], "deps": [r], "joint": None}
        self.assertEqual(undecided.status(d, P), "FIRM holds")

    def test_conditional_verdict_reading_unmeasured_is_undecided(self):
        d = {"side": "depends", "flips": [], "deps": [{"key": "market.agents", "flips": []}], "joint": None}
        self.assertEqual(undecided.status(d, load()), "UNDECIDED")


class Audit(unittest.TestCase):
    def test_every_input_has_a_class_and_unmeasured_ones_a_range(self):
        P = load()
        for k, m in P.meta.items():
            self.assertIn(m.get("cls"), CLASSES, k)
            if m["cls"] == "UNMEASURED":
                self.assertTrue(("lo" in m and "hi" in m) or "alts" in m, k)
                self.assertIn(m.get("settle"), ("measure", "decide"), k)
                if "lo" in m:
                    self.assertLessEqual(m["lo"], m["hi"], k)
            if P.src[k].startswith("assumption"):
                self.assertIn(m["cls"], ("UNMEASURED", "MODEL"), k)       # an assumption is never presented as more

    def test_measured_inputs_cite_a_file_or_url_and_a_date(self):
        P = load()
        for k, m in P.meta.items():
            if m["cls"] == "MEASURED":
                s = P.src[k]
                self.assertTrue(re.search(r"20\d\d", s), k)
                self.assertTrue(re.search(r"(/|\.json|\.md|\.ai|\.com|arXiv)", s), k)

    def test_counts_before_and_after(self):
        before, after = inputs.counts(load())
        self.assertEqual(sum(before.values()), 155)                 # 4316407 had 155 entries
        # ba4f95e added 10 and removed 7; the growth model added 11 (growth.*, seats.fee_rule) and removed 1;
        # the 27 Oct proposals (H1, H2, B1) added 11 (holding.*, capacity.*); spec §65 (29 Oct) added 2
        # (supply.unbrowse_tge_share, supply.builders_share); spec §66 (29 Oct) removed 1 (a zero-valued share
        # for the old token's holders, which was in the 155); spec §68 (29 Oct) removed 2 (supply.unbrowse_tge_share,
        # supply.builders_share) and added 1 (supply.team_launch_buy_share); spec §80 (2 Nov) added 5 (bounty.*, read by D1);
        # the current economy (4 Nov, V1-V10) added 29 (economy.*); the stake-bidding proposal (V11-V13) added 9 (bid.*);
        # behaviour (V14-V15) added 21 (psych.*) and economy.max_trade_share; the entry fee (V16) added 2 (bid.fee_*);
        # route shares (V17) added 2 (bid.share_*); the S-curve (V18) added 6 (scurve.*);
        # acceleration (V19) added 4 (accel.*); the coupled system (V21) added 5 (system.*); bounty claiming (V22) added 3; the optimisation levers (V23) added 6; the airdrop and bounty budget (V24) added 9; curation (V25) added 9; the three economies, coupled (V26), added 27 (royalty.*); fraud designs (V27) added 4; KPI levers (V28) added 3; UNB's value (V29) added 2; the discovery basis and outside holders' give-back and the price anchor added 3
        self.assertEqual(sum(after.values()) - sum(before.values()), 210 - len(inputs.REMOVED))
        self.assertEqual(sum(after.values()), len(load()))
        self.assertIn("## Count per class", inputs.render(load()))


if __name__ == "__main__":
    unittest.main()
