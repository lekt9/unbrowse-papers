"""Seeded regression tests for the simulations: small configurations whose numbers are pinned, the fast scripts run
end to end, and the shared helpers in simkit.

    python3 -I sim/test_sims.py            # prints SIM_CHECK_PASSED

A pinned number changes only with a deliberate change to that simulation, in the same commit, with the reason in it.
"""
import importlib.util
import math
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

SIM = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SIM))
import simkit  # noqa: E402


def load_sim(folder: str, module: str = "sim"):
    """Import sim/<folder>/<module>.py under a unique name (every folder has its own sim.py)."""
    path = SIM / folder / f"{module}.py"
    spec = importlib.util.spec_from_file_location(f"{folder.replace('-', '_')}_{module}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Simkit(unittest.TestCase):
    def test_seed_mean_sums_in_seed_order(self):
        got = simkit.seed_mean(lambda s: {"a": s, "b": 2.0 * s}, range(1, 5))
        self.assertEqual(got, {"a": 2.5, "b": 5.0})

    def test_seed_mean_can_skip_nan(self):
        rows = {1: {"a": 1.0, "b": math.nan}, 2: {"a": 3.0, "b": 4.0}}
        self.assertEqual(simkit.seed_mean(rows.get, (1, 2), skip_nan=True), {"a": 2.0, "b": 2.0})
        self.assertTrue(math.isnan(simkit.seed_mean(rows.get, (1, 2))["b"]))

    def test_table_rows_and_missing_cells(self):
        res = {"x": {"k": 0.5}, "y": {}}
        rows = [("k", "Share", "{:.0%}")]
        self.assertEqual(simkit.table_rows(rows, res, ["x", "y"], missing="-"), ["| Share | 50% | - |"])
        self.assertEqual(simkit.table_rows(rows, res, ["x", "y"], missing=math.nan), ["| Share | 50% | nan% |"])
        with self.assertRaises(KeyError):
            simkit.table_rows(rows, res, ["x", "y"])

    def test_parameter_files_load(self):
        self.assertIn("bounty", simkit.protocol_params())
        self.assertIn("supply", simkit.calc_params())

    def test_write_outputs(self):
        with tempfile.TemporaryDirectory() as d:
            simkit.write_outputs(d, "t.md", "| a |\n", "r.json", {"a": 1.5})
            self.assertEqual(pathlib.Path(d, "t.md").read_text(), "| a |\n")
            self.assertEqual(pathlib.Path(d, "r.json").read_text(), '{\n "a": 1.5\n}')


class StakeShare(unittest.TestCase):
    def test_stake_backs_share_90_days(self):
        ss = load_sim("stake-share-2026-10-28")
        p = ss.Params(design="backs", days=90, seed=1)
        out = ss.summarise(p, *ss.run(p))
        pinned = {"fail_rate_90": 0.09908358297118265, "top10_fee_share": 0.6871184894406402,
                  "top10_stake_share": 0.41920194082571227, "unb_locked_m": 6.4370309528565315,
                  "withheld_share_of_claims": 0.31739725038320815}
        for k, v in pinned.items():
            self.assertAlmostEqual(out[k], v, delta=1e-9 * max(1.0, abs(v)), msg=k)

    def test_same_seed_same_result(self):
        ss = load_sim("stake-share-2026-10-28")
        p = ss.Params(design="buys", days=60, seed=3)
        a, b = ss.summarise(p, *ss.run(p)), ss.summarise(p, *ss.run(p))
        self.assertEqual(a.keys(), b.keys())
        for k in a:
            self.assertTrue(a[k] == b[k] or (math.isnan(a[k]) and math.isnan(b[k])), k)


class Contest(unittest.TestCase):
    def test_small_contest_counts(self):
        cs = load_sim("contest-2026-10-28")
        p = cs.Params(routes=60, wallets=20, epochs=90, seed=1)
        w, st = cs.run(p)
        stats = cs.summarise(p, w, st)["stats"]
        self.assertEqual({k: stats[k] for k in ("offers", "contests", "right", "wrong_inc", "wrong_chal", "chal_wins")},
                         {"offers": 346, "contests": 41, "right": 37, "wrong_inc": 4, "wrong_chal": 0, "chal_wins": 1})
        self.assertEqual(stats["right"] + stats["wrong_inc"] + stats["wrong_chal"], stats["contests"])


try:
    import numpy  # noqa: F401  (serving and launch need it; CI installs it, the stdlib-only run skips these)
    HAVE_NUMPY = True
except ImportError:
    HAVE_NUMPY = False


@unittest.skipUnless(HAVE_NUMPY, "numpy not installed (uv run --with numpy --with scipy python -I sim/test_sims.py)")
class Serving(unittest.TestCase):
    def test_bait_and_switch_small_run(self):
        sv = load_sim("serving-2026-10-28")
        pinned = {"market": (0.8988587038495701, 0.9911009066684543, 0.03567216184542949),
                  "seats": (0.921379541269044, 0.9955801104972376, 0.014159773557971869)}
        for design, (first, ok, dark) in pinned.items():
            p = dict(sv.DEFAULTS, design=design, routes=200, days=60, calls_day=2000, attack_share=0.2, t_attack=30)
            with numpy.errstate(invalid="ignore"):          # the pre-attack window is empty in a 60-day run
                out = sv.run(p, 1)
            for k, v in (("first_post", first), ("ok_post", ok), ("dark_default_post", dark)):
                self.assertAlmostEqual(float(out[k]), v, delta=1e-12, msg=(design, k))


@unittest.skipUnless(HAVE_NUMPY, "numpy not installed")
class LaunchPool(unittest.TestCase):
    def test_pool_moves_are_in_the_ledger(self):
        try:
            launch = load_sim("launch-2026-10-27")
        except ImportError as e:                          # scipy missing
            self.skipTest(str(e))
        L = launch.ledger_new(1000.0, pool=400.0, outside=600.0, buyer=0.0)
        pool = launch.AmmPool(400.0, 400.0, 0.01, L)
        got = pool.buy(100.0, "buyer")
        self.assertAlmostEqual(L["buyer"], got)
        self.assertAlmostEqual(L["pool"], pool.x)
        self.assertAlmostEqual(pool.fees_usdc, 1.0)
        back = pool.sell(got, "buyer")
        self.assertLess(back, 100.0)                       # the round trip pays the fee twice
        price = pool.y / pool.x
        k = pool.x * pool.y
        pool.move_price(4.0)                               # an outside trade: price x4, constant product kept
        self.assertAlmostEqual(pool.y / pool.x, 4.0 * price)
        self.assertAlmostEqual(pool.x * pool.y, k)
        self.assertAlmostEqual(L["pool"] + L["outside"] + L["buyer"], 1000.0)
        with self.assertRaises(launch.LedgerError):
            launch.ledger_move(L, "buyer", "outside", L["buyer"] + 1.0)


class Scripts(unittest.TestCase):
    """Fast scripts run end to end in a scratch copy of the repo layout, so the committed outputs are never touched."""

    def run_copy(self, folder: str, script: str) -> tuple[str, pathlib.Path]:
        tmp = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        shutil.copytree(SIM / folder, tmp / "sim" / folder)
        shutil.copy(SIM / "simkit.py", tmp / "sim" / "simkit.py")
        for part in ("protocol", "calc"):
            (tmp / part).mkdir()
            shutil.copy(pathlib.Path(simkit.REPO) / part / "params.toml", tmp / part / "params.toml")
        out = subprocess.run([sys.executable, "-I", str(tmp / "sim" / folder / script)], capture_output=True, text=True,
                             timeout=300, cwd=tmp)
        self.assertEqual(out.returncode, 0, out.stderr[-2000:])
        return out.stdout, tmp / "sim" / folder

    def test_bounty_rules_hold(self):
        stdout, out = self.run_copy("bounty-2026-11-02", "run.py")
        self.assertIn("BOUNTY_SIM_PASSED", stdout)
        self.assertEqual((out / "results.md").read_text(), (SIM / "bounty-2026-11-02" / "results.md").read_text())

    def test_design_search_reproduces_its_tables(self):
        stdout, out = self.run_copy("design-opt-2026-10-26", "optimize.py")
        self.assertIn("DESIGN_OPT_DONE", stdout)
        self.assertEqual((out / "RESULTS.md").read_text(), (SIM / "design-opt-2026-10-26" / "RESULTS.md").read_text())


if __name__ == "__main__":
    res = unittest.main(exit=False, verbosity=1).result
    if res.wasSuccessful():
        print(f"SIM_CHECK_PASSED ({res.testsRun} tests)")
    sys.exit(0 if res.wasSuccessful() else 1)
