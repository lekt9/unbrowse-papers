"""host-binding analyze.py: registrable domains under the public suffix rules, CSP source parsing and matching.
(The full analysis needs the public suffix list, which is not in the repo; these test its parts.)"""
import os
import pathlib
import sys
import tempfile
import unittest

SIM = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SIM))
import simkit  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for _name in ("analyze",):              # every folder has its own sim.py: drop another folder's from the cache
    sys.modules.pop(_name, None)
import analyze  # noqa: E402

FOLDER = "host-binding-2026-10-29"
PSL = """// a tiny public suffix list
com
uk
co.uk
*.ck
!www.ck
// ===BEGIN PRIVATE DOMAINS===
github.io
"""


class Domains(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a = analyze
        with tempfile.NamedTemporaryFile("w", suffix=".dat", delete=False) as f:
            f.write(PSL)
        cls.psl = cls.a.load_psl(f.name)
        os.unlink(f.name)

    def test_load_psl_sorts_rules(self):
        rules, exc, wild, private = self.psl
        self.assertIn("co.uk", rules)
        self.assertEqual(exc, {"www.ck"})
        self.assertEqual(wild, {"ck"})
        self.assertEqual(private, {"github.io"})

    def test_registrable(self):
        reg = lambda h: self.a.registrable(h, self.psl)
        self.assertEqual(reg("api.shop.example.com"), "example.com")
        self.assertEqual(reg("a.b.example.co.uk"), "example.co.uk")
        self.assertEqual(reg("x.y.foo.ck"), "y.foo.ck")             # wildcard: foo.ck is itself a suffix
        self.assertEqual(reg("www.ck"), "www.ck")                   # exception rule
        self.assertEqual(reg("me.github.io"), "me.github.io")
        self.assertEqual(reg("Shop.Example.COM"), "example.com")

    def test_host_of(self):
        self.assertEqual(self.a.host_of("https://API.Example.com:8443/v1?q=1"), "api.example.com")
        self.assertEqual(self.a.host_of("http://[::1"), "")         # malformed URL is no host, not an error

    def test_csp(self):
        rec = {"csp": "default-src 'self'; connect-src https://api.example.com *.cdn.net",
               "metaCsp": ["default-src https:"]}
        pols = self.a.csp_sources(rec)
        self.assertEqual(pols, [["https://api.example.com", "*.cdn.net"], ["https:"]])
        self.assertEqual(self.a.csp_kind("api.example.com", pols), "exact")
        self.assertEqual(self.a.csp_kind("img.cdn.net", pols), "wildcard")
        self.assertEqual(self.a.csp_kind("other.org", pols[:1]), None)
        self.assertIsNone(self.a.csp_kind("x.org", []))


if __name__ == "__main__":
    unittest.main()
