"""The CLI (calc/__main__.py) called in-process: exit statuses and what each subcommand prints."""
import contextlib
import io
import unittest

from _path import ROOT  # noqa: F401
from calc import __main__ as cli


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main(list(argv))
    return code, out.getvalue(), err.getvalue()


class Cli(unittest.TestCase):
    def test_list_prints_every_question_in_report_order(self):
        code, out, _ = run("list")
        self.assertEqual(code, 0)
        lines = out.splitlines()
        self.assertEqual(len(lines), 92)
        self.assertTrue(lines[0].startswith("M1    map"))
        self.assertTrue(lines[-1].startswith("V25 "))

    def test_params_prints_value_and_source(self):
        code, out, _ = run("params")
        self.assertEqual(code, 0)
        self.assertIn("pool.depth_usd = 100000  # ", out)

    def test_run_applies_a_set(self):
        code, out, _ = run("run", "--set", "fees.fee_usd=0.001", "Q6")
        self.assertEqual(code, 0)
        self.assertIn("`fees.fee_usd` = 0.001", out)

    def test_bad_parameter_is_exit_2_with_one_line(self):
        code, out, err = run("run", "--set", "fees.nope=1", "Q6")
        self.assertEqual(code, 2)
        self.assertEqual(err.strip(), "calc: unknown parameter 'fees.nope'; see calc/params.toml")
        self.assertEqual(out, "")

    def test_unparsable_value_is_exit_2(self):
        code, _, err = run("run", "--set", "pool.depth_usd=deep", "Q5")
        self.assertEqual(code, 2)
        self.assertIn("--set pool.depth_usd=deep: expected a int", err)

    def test_unknown_question_is_exit_1(self):
        code, _, err = run("ask", "Q999")
        self.assertEqual(code, 1)
        self.assertIn("unknown question 'Q999'", err)

    def test_headline_is_json(self):
        import json
        code, out, _ = run("headline")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["map"]["peak_month"], 60)


if __name__ == "__main__":
    unittest.main()
