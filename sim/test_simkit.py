"""sim/simkit.py: seed averaging, table rows, parameter files, output writing and the per-folder test helpers."""
import math
import os
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import simkit  # noqa: E402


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


class Helpers(unittest.TestCase):
    def test_fresh_import_replaces_another_folders_sim(self):
        a = simkit.fresh_import("stake-share-2026-10-28", "sim")
        b = simkit.fresh_import("contest-2026-10-28", "sim")
        self.assertIsNot(a, b)
        self.assertTrue(b.__file__.endswith(os.path.join("contest-2026-10-28", "sim.py")))

    def test_run_copy_leaves_the_tree_alone(self):
        before = (pathlib.Path(simkit.SIM) / "bounty-2026-11-02" / "results.md").stat().st_mtime_ns
        stdout, out = simkit.run_copy("bounty-2026-11-02", "run.py")
        self.assertIn("BOUNTY_SIM_PASSED", stdout)
        self.assertNotEqual(pathlib.Path(out).resolve(), (pathlib.Path(simkit.SIM) / "bounty-2026-11-02").resolve())
        self.assertEqual((pathlib.Path(simkit.SIM) / "bounty-2026-11-02" / "results.md").stat().st_mtime_ns, before)

    def test_have(self):
        self.assertTrue(simkit.have("json"))
        self.assertFalse(simkit.have("no_such_module_xyz"))


if __name__ == "__main__":
    unittest.main()
