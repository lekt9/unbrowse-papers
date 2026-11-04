"""bounty run.py: the rules model passes its own checks and rewrites results.md unchanged; the release split and the
Stake state machine on their own."""
import pathlib
import os
import sys
import unittest

SIM = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SIM))
import simkit  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for _name in ("run",):              # every folder has its own sim.py: drop another folder's from the cache
    sys.modules.pop(_name, None)
import run  # noqa: E402

FOLDER = "bounty-2026-11-02"


class Script(unittest.TestCase):
    def test_runs_and_reproduces_results(self):
        stdout, out = simkit.run_copy(FOLDER, "run.py")
        self.assertIn("BOUNTY_SIM_PASSED", stdout)
        self.assertEqual(pathlib.Path(out, "results.md").read_text(), (SIM / FOLDER / "results.md").read_text())


class Rules(unittest.TestCase):
    def setUp(self):
        self.b = run

    def test_release_conserves_and_rounds_down(self):
        r = self.b.release(1001)
        self.assertEqual(r["builder_net"] + r["burn"] + r["platform"] + r["left"], 1001)
        self.assertEqual(r["left"], 1001 - 1001 * self.b.bps(self.b.BETA) // 10_000)

    def test_named_call_releases_once_and_reopen_bars_the_pair(self):
        b = self.b
        st = b.Stake(10 * b.MIN)
        st.report(1, 7, 0)
        line = b.Line(True, True, b.ROUTE_FEE, 1, (0, 0))
        self.assertFalse(st.releasable(0, 0, b.Line(True, True, b.ROUTE_FEE, 1, None), b.ROUTE_FEE))
        self.assertFalse(st.releasable(0, 0, b.Line(False, True, b.ROUTE_FEE, 1, (0, 0)), b.ROUTE_FEE))
        self.assertFalse(st.releasable(0, 0, b.Line(True, True, b.ROUTE_FEE - 1, 1, (0, 0)), b.ROUTE_FEE))
        self.assertTrue(st.release(0, 0, line, b.ROUTE_FEE))
        self.assertFalse(st.release(0, 0, line, b.ROUTE_FEE))          # one release per stake
        st.reopen()
        st.report(1, 7, 2)                                              # same builder and route after a reopen
        self.assertFalse(st.releasable(0, 1, b.Line(True, True, b.ROUTE_FEE, 3, (0, 1)), b.ROUTE_FEE))

    def test_silence_burns_and_a_late_report_does_not(self):
        b = self.b
        st = b.Stake(10 * b.MIN)
        st.report(1, 1, 0)
        self.assertFalse(st.burns(b.WINDOW - 1))
        self.assertTrue(st.burns(b.WINDOW))
        late = b.Stake(10 * b.MIN)
        late.withdraw_from = 0
        late.report(2, 2, 0)
        self.assertFalse(late.burns(b.WINDOW + 1))


if __name__ == "__main__":
    unittest.main()
