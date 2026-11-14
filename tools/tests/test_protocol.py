"""tools/protocol.py: placeholders, the bare-number lint, Lean citations and the full check."""
import contextlib
import importlib.util
import io
import pathlib
import unittest

TOOLS = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("protocol", TOOLS / "protocol.py")
protocol = importlib.util.module_from_spec(spec)
spec.loader.exec_module(protocol)


class Fill(unittest.TestCase):
    def setUp(self):
        self.P = protocol.load()

    def test_value_modes(self):
        P = self.P
        share = next(k for k, e in P.items() if e["unit"] == "share" and isinstance(e["v"], float))
        self.assertEqual(protocol.fill(P, f"{{{{{share}:pct}}}}"), protocol.pct(P[share]["v"]))
        self.assertEqual(protocol.fill(P, f"{{{{{share}:status}}}}"), P[share]["status"])
        used = set()
        protocol.fill(P, f"a {{{{{share}}}}} b", used)
        self.assertEqual(used, {share})

    def test_unknown_key_and_bad_mode_raise(self):
        with self.assertRaisesRegex(protocol.PlaceholderError, "names unknown parameter 'no.such'"):
            protocol.fill(self.P, "{{no.such}}")
        count = next(k for k, e in self.P.items() if e["unit"] == "count")
        with self.assertRaises(protocol.PlaceholderError):
            protocol.fill(self.P, f"{{{{{count}:pct}}}}")
        with self.assertRaises(protocol.PlaceholderError):
            protocol.fill(self.P, f"{{{{{count}:shout}}}}")

    def test_number_formats(self):
        self.assertEqual(protocol.num(1_000_000), "1,000,000")
        self.assertEqual(protocol.num(0.125), "0.125")
        self.assertEqual(protocol.pct(0.05), "5%")
        self.assertEqual(protocol.pct(0.125), "12.5%")


class Lint(unittest.TestCase):
    def test_bare_number_is_reported_with_its_path_and_line(self):
        bad = protocol.lint(protocol.SPEC_DIR / "x.md", "intro\nthe fee is 42 USDC")
        self.assertEqual(bad, ["protocol/spec/x.md:2: bare number '42' (use a {{param}}, or code for a formula)"])

    def test_allowed_numbers_are_not_reported(self):
        text = "See §12.3, R8.9 and Draft 51, item 4, 2 November 2026, `x = 42`, ERC-8004 and {{fees.burn}}."
        self.assertEqual(protocol.lint(protocol.SPEC_DIR / "x.md", text), [])

    def test_lean_citations_cover_every_namespace(self):
        for ns in protocol.LEAN_NS:
            self.assertEqual(len(protocol.check_lean_cites("x.md", f"see {ns}.no_such_theorem_xyz")), 1, ns)
        self.assertEqual(protocol.check_lean_cites("x.md", "see UnbContest.lean"), [])


class Check(unittest.TestCase):
    def test_repository_passes(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = protocol.check()
        self.assertEqual(code, 0, out.getvalue()[-2000:])
        self.assertIn("PROTOCOL_CHECK_PASSED", out.getvalue())

    def test_sums_and_params_checks_find_a_broken_table(self):
        P = protocol.load()
        P["fees.burn"] = {**P["fees.burn"], "v": P["fees.burn"]["v"] + 0.01}
        self.assertTrue(any("detail-fee split sums to" in e for e in protocol.check_sums(P)))
        P["fees.burn"] = {**P["fees.burn"], "status": "maybe"}
        self.assertTrue(any("status 'maybe'" in e for e in protocol.check_params(P)))


if __name__ == "__main__":
    unittest.main()
