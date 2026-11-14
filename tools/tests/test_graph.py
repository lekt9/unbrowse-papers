"""tools/protocol.py graph: extraction (rules, decisions, Lean, calc), cycles, staleness after an edit, and review
clearing it."""
import importlib.util
import pathlib
import re
import tempfile
import unittest

TOOLS = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("protocol", TOOLS / "protocol.py")
protocol = importlib.util.module_from_spec(spec)
spec.loader.exec_module(protocol)

SPEC = """## 9. Test chapter

### 9.1 First

**R9.1** The base rule. It names {{fees.burn}} and `UnbPool.fresh_bond_zero`.

**R9.2** Builds on R9.1, and on R9.4 to R9.5.
Assumes: R9.3, fees.website

**R9.3** Cites R9.4.

*Informative.* Text after this marker belongs to no rule, even when it cites R9.2.

### 9.2 Second

**R9.4** Cites R9.3, so R9.3 and R9.4 form a cycle.

**R9.4a** Stands alone.

**R9.5** Cites R9.4a and R9.99, which nothing defines.
"""
PAPER = "# Title\n\nIntro.\n\n## 1. Model\n\nUses R9.2 and {{fees.website}}.\n\n## 1. Model\n\nA repeated heading.\n"


def node(kind, text, uses=(), assumes=()):
    n = {"kind": kind, "where": "test", "text": text, "dangling": [], **{k: set() for k in protocol.EDGE_KINDS}}
    n["uses"], n["assumes"] = set(uses), set(assumes)
    return n


class Extraction(unittest.TestCase):
    def setUp(self):
        self.N = protocol.graph_nodes(spec=[("protocol/spec/09-test.md", SPEC)], papers=[("test.md", PAPER)])

    def test_rules_end_at_the_next_rule_heading_or_informative_marker(self):
        rules = protocol.split_rules("x", SPEC)
        self.assertEqual([r for r, _, _ in rules], ["R9.1", "R9.2", "R9.3", "R9.4", "R9.4a", "R9.5"])
        self.assertNotIn("Informative", dict((r, t) for r, _, t in rules)["R9.3"])

    def test_uses_rules_ranges_params_and_lean(self):
        N = self.N
        self.assertEqual(N["R9.1"]["uses"], {"fees.burn", "UnbPool.fresh_bond_zero"})
        self.assertEqual(N["R9.2"]["uses"], {"R9.1", "R9.4", "R9.4a", "R9.5"})   # the range takes R9.4a
        self.assertEqual(N["UnbPool.fresh_bond_zero"]["kind"], "lean")
        self.assertTrue(N["UnbPool.fresh_bond_zero"]["text"].startswith("theorem fresh_bond_zero"))

    def test_assumes_line_is_its_own_edge_kind(self):
        self.assertEqual(self.N["R9.2"]["assumes"], {"R9.3", "fees.website"})
        self.assertNotIn("R9.3", self.N["R9.2"]["uses"])

    def test_dangling_reference_is_kept_aside(self):
        self.assertEqual(self.N["R9.5"]["dangling"], ["R9.99"])
        self.assertEqual(self.N["R9.5"]["uses"], {"R9.4a"})

    def test_paper_sections_are_keyed_by_heading(self):
        N = self.N
        self.assertIn("test.md#title", N)
        self.assertEqual(N["test.md#1-model"]["uses"], {"R9.2", "fees.website"})
        self.assertIn("test.md#1-model-1", N)

    def test_lean_names_use_the_parameters_that_list_them(self):
        P = protocol.load()
        k = next(k for k, e in P.items() if e.get("lean"))
        N = protocol.graph_nodes(P, spec=[], papers=[])
        self.assertIn(k, N[P[k]["lean"][0]]["uses"])

    def test_repository_has_a_node_for_every_rule_definition(self):
        defs = sum(len(re.findall(r"^\*\*R\d+\.\d+[a-z]?\*\*", protocol.read(f), re.M)) for f in protocol.spec_files())
        N = protocol.graph_nodes()
        self.assertEqual(sum(e["kind"] == "rule" for e in N.values()), defs)
        self.assertEqual(sum(e["kind"] == "param" for e in N.values()), len(protocol.load()))


class Cycles(unittest.TestCase):
    def nodes(self, a_text="a"):
        return {"A": node("rule", a_text, ["B"]), "B": node("rule", "b", ["A", "p"]), "C": node("rule", "c", ["A"]),
                "D": node("rule", "d", ["p"]), "p": node("param", "1")}

    def test_a_cycle_is_one_component_and_hashing_terminates(self):
        G = protocol.graph(self.nodes())
        self.assertIn(["A", "B"], G["sccs"])
        order = [m for c in G["sccs"] for m in c]
        self.assertLess(order.index("p"), order.index("A"))     # what a component relies on comes first
        self.assertLess(order.index("B"), order.index("C"))

    def test_an_edit_inside_a_cycle_rehashes_the_cycle_and_downstream_only(self):
        before, after = protocol.graph(self.nodes()), protocol.graph(self.nodes("a, edited"))
        for n in ("A", "B", "C"):
            self.assertNotEqual(before["hash"][n], after["hash"][n], n)
        for n in ("D", "p"):
            self.assertEqual(before["hash"][n], after["hash"][n], n)

    def test_whitespace_and_comments_do_not_change_a_hash(self):
        self.assertEqual(protocol.graph(self.nodes("a"))["hash"], protocol.graph(self.nodes("  a <!-- note -->\n"))["hash"])

    def test_stale_reports_the_edited_member_not_itself(self):
        lock = protocol.graph_lock(protocol.graph(self.nodes()))
        stale = {s["id"]: s for s in protocol.graph_stale(protocol.graph(self.nodes("a, edited")), lock)}
        self.assertEqual(stale["A"]["status"], "changed")
        self.assertEqual(stale["A"]["because"], [])                # B moved only because A did
        self.assertEqual(stale["B"]["because"], [("A", "uses", ["A"])])
        self.assertEqual(stale["C"]["because"], [("A", "uses", ["A"])])
        self.assertNotIn("D", stale)


class Staleness(unittest.TestCase):
    """The repository graph, with one rule edited in memory."""

    @classmethod
    def setUpClass(cls):
        cls.spec = [(protocol.rel(f), protocol.read(f)) for f in protocol.spec_files()]
        cls.G = protocol.graph(protocol.graph_nodes(spec=cls.spec))
        cls.lock = protocol.graph_lock(cls.G)
        N, in_cycle = cls.G["nodes"], {m for c in cls.G["sccs"] if len(c) > 1 for m in c}
        cls.rule = next(n for n in sorted(N, key=protocol.node_key)      # a rule outside any cycle, with dependents
                        if N[n]["kind"] == "rule" and n not in in_cycle and any(n in e["uses"] for e in N.values()))
        cls.direct = [n for n, e in N.items() if cls.rule in e["uses"]]
        edited = [(n, re.sub(rf"^(\*\*{re.escape(cls.rule)}\*\*)", r"\1 Edited.", t, flags=re.M)) for n, t in cls.spec]
        cls.E = protocol.graph(protocol.graph_nodes(spec=edited))

    def test_fresh_lock_has_nothing_stale(self):
        self.assertEqual(protocol.graph_stale(self.G, self.lock), [])

    def test_edit_flags_the_rule_and_everything_downstream(self):
        stale = {s["id"]: s for s in protocol.graph_stale(self.E, self.lock)}
        self.assertEqual(stale[self.rule]["status"], "changed")
        self.assertTrue(self.direct)
        for n in self.direct:
            self.assertIn(n, stale)
        down = {n for _, n, _ in protocol.graph_walk(self.E, self.rule, down=True)}
        self.assertEqual(set(stale) - {self.rule}, down)
        some = stale[self.direct[0]]
        self.assertTrue(any(self.rule in why for _, _, why in some["because"]), some)

    def test_review_clears_only_what_it_records(self):
        lock = {"nodes": dict(self.lock["nodes"])}
        protocol.graph_review(self.E, lock, [self.rule])
        left = {s["id"] for s in protocol.graph_stale(self.E, lock)}
        self.assertNotIn(self.rule, left)
        self.assertIn(self.direct[0], left)                       # dependents still need their own review
        protocol.graph_review(self.E, lock, sorted(left))
        self.assertEqual(protocol.graph_stale(self.E, lock), [])
        with self.assertRaises(KeyError):
            protocol.graph_review(self.E, lock, ["R99.*"])

    def test_lock_round_trips_with_one_line_per_node(self):
        with tempfile.TemporaryDirectory() as d:
            path = pathlib.Path(d) / "graph.lock"
            protocol.lock_dump(self.lock, path)
            back = protocol.lock_load(path)
            self.assertEqual(back["nodes"], self.lock["nodes"])
            self.assertEqual(len(path.read_text().splitlines()), len(self.lock["nodes"]) + 6)

    def test_walks_and_markdown(self):
        deps = protocol.graph_walk(self.G, self.rule, down=False, depth=1)
        self.assertTrue(all(d == 1 for d, _, _ in deps))
        self.assertEqual({n for _, n, _ in deps}, self.G["nodes"][self.rule]["uses"])
        md = protocol.graph_md(self.G)
        self.assertIn(f'### <a id="{self.rule.lower().replace(".", "-")}"></a>{self.rule}', md)


NOTES = """# Log

## 47. Fees

Intro.

### 47.2 The split

Adopted.

## 48. Next

Text.

## 47. Fees, again

A second heading with the same number.
"""

LEAN = """/- header comment naming namespace Fake -/
namespace Demo

/-- doc comment -/
def base (n : Nat) : Nat := n + 1  -- a line comment naming other

def other : Nat := base 2

end Demo

namespace Use
open Demo in
theorem uses_base : other = 3 := by
  simp [other, base]

def label : String := s!"base {Demo.other}"
end Use

theorem loose : True := trivial
"""


class Decisions(unittest.TestCase):
    def test_sections_hold_their_subsections_and_shared_numbers_merge(self):
        D = protocol.decision_nodes(NOTES)
        self.assertEqual(set(D), {"§47", "§47.2", "§48"})
        self.assertIn("Adopted.", D["§47"][1])
        self.assertNotIn("Text.", D["§47"][1])
        self.assertIn("A second heading", D["§47"][1])
        self.assertNotIn("Intro.", D["§47.2"][1])

    def test_references_follow_the_document_named_before_them(self):
        refs = protocol.sec_refs
        self.assertEqual(refs("(spec §38.2, §50.1 item two; whitepaper §6, §17)", False), {"38.2", "50.1"})
        self.assertEqual(refs("whitepaper §5", False), set())
        self.assertEqual(refs("§68.2 item 1, §80", True), {"68.2", "80"})
        self.assertEqual(refs("calc/COMPARABLES.md §10; spec §33.2", True), {"33.2"})
        self.assertEqual(protocol.resolve_secs({"47.2.3", "99"}, protocol.decision_nodes(NOTES)), {"§47.2", "§99"})

    def test_an_edited_decision_flags_its_parameters_and_what_they_feed(self):
        notes = protocol.read(protocol.NOTES)
        G = protocol.graph(protocol.graph_nodes(notes=notes))
        lock = protocol.graph_lock(G)
        self.assertIn("§47.2", G["nodes"]["fees.contributor"]["decided"])
        edited = re.sub(r"^(### 47\.2 .*)$", r"\1\n\nAn edit.", notes, count=1, flags=re.M)
        self.assertNotEqual(edited, notes)
        E = protocol.graph(protocol.graph_nodes(notes=edited))
        stale = {s["id"]: s for s in protocol.graph_stale(E, lock)}
        self.assertEqual(stale["§47.2"]["status"], "changed")
        self.assertEqual(stale["fees.contributor"]["status"], "stale")
        self.assertIn("§47.2", protocol.stale_line(stale["fees.contributor"]))
        self.assertTrue(any(n.startswith("calc:V") for n in stale), "the calc questions reading the split")


class Lean(unittest.TestCase):
    def test_comments_and_strings_are_blanked_but_interpolations_kept(self):
        code = protocol.lean_code(LEAN)
        self.assertEqual(code.count("\n"), LEAN.count("\n"))
        self.assertNotIn("Fake", code)
        self.assertNotIn("a line comment", code)
        self.assertIn("{Demo.other}", code)
        self.assertNotIn('"base', code)

    def test_declarations_and_their_references(self):
        decls = protocol.lean_decls({"Demo.lean": LEAN})
        self.assertEqual(set(decls), {"Demo.base", "Demo.other", "Use.uses_base", "Use.label", "Demo.loose"})
        self.assertEqual(decls["Use.uses_base"]["decl"], "theorem")
        refs = protocol.lean_refs(decls)
        self.assertEqual(refs["Demo.other"], {"Demo.base"})              # same namespace
        self.assertEqual(refs["Use.uses_base"], {"Demo.base", "Demo.other"})   # through `open Demo in`
        self.assertEqual(refs["Use.label"], {"Demo.other"})              # inside an interpolation
        self.assertEqual(refs["Demo.base"], set())

    def test_every_repository_declaration_is_a_node(self):
        N = protocol.graph_nodes()
        lean = [n for n, e in N.items() if e["kind"] == "lean"]
        count = sum(len(re.findall(r"^(?:private\s+|noncomputable\s+)*(?:theorem|lemma|def|abbrev|structure|inductive|class)\s",
                                   protocol.lean_code(t), re.M)) for t in protocol.lean_files().values())
        self.assertEqual(len(lean), count)

    def test_editing_a_def_flags_the_theorems_that_use_it(self):
        files = protocol.lean_files()
        G = protocol.graph(protocol.graph_nodes(lean=files))
        N = G["nodes"]
        d, t = next((d, t) for t, e in sorted(N.items()) if e["kind"] == "lean" and e["decl"] == "theorem"
                    for d in sorted(e["uses"]) if N.get(d, {}).get("decl") == "def")
        f, line = N[d]["where"].split("/")[1].split(":")
        lines = files[f].split("\n")
        lines.insert(int(line), "  edited")                    # an indented line: part of the def's body
        E = protocol.graph(protocol.graph_nodes(lean={**files, f: "\n".join(lines)}))
        stale = {s["id"]: s for s in protocol.graph_stale(E, protocol.graph_lock(G))}
        self.assertEqual(stale[d]["status"], "changed")
        self.assertEqual(stale[t]["status"], "stale")
        self.assertIn("re-run the proof", protocol.stale_line(stale[t]))


class Calc(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.calc = protocol.calc_params_raw()
        cls.G = protocol.graph(protocol.graph_nodes(calc=cls.calc))
        cls.N = cls.G["nodes"]

    def test_questions_load_with_their_code_and_params(self):
        qs, err = protocol.calc_questions()
        self.assertEqual(err, "")
        self.assertEqual(sum(e["kind"] == "question" for e in self.N.values()), len(qs))
        v1 = self.N["calc:V1"]
        self.assertIn("def v1(P):", v1["text"])
        self.assertIn("calc/economy.py", v1["uses"])
        self.assertIn("R4.1", v1["cites"])   # a rule the question cites that the spec still states (R6.25, the bond, is gone)
        self.assertIn("fees.contributor", self.N["calc/economy.py"]["uses"])   # a protocol key the module reads

    def test_calc_params_keep_their_class_and_mirror_protocol_params(self):
        self.assertEqual(self.N["calc:supply.reserve_share"]["cls"], self.calc["supply.reserve_share"]["cls"])
        self.assertIn("allocation.reserve", self.N["calc:supply.reserve_share"]["mirrors"])

    def test_editing_a_calc_param_flags_its_questions(self):
        q = next(n for n in sorted(self.N) if self.N[n]["kind"] == "question" and
                 any(d.startswith("calc:") and "." in d for d in self.N[n]["uses"]))
        k = sorted(d for d in self.N[q]["uses"] if d.startswith("calc:") and "." in d)[0]
        key = k.removeprefix("calc:")
        edited = {**self.calc, key: {**self.calc[key], "v": "edited"}}
        E = protocol.graph(protocol.graph_nodes(calc=edited))
        stale = {s["id"]: s for s in protocol.graph_stale(E, protocol.graph_lock(self.G))}
        self.assertEqual(stale[k]["status"], "changed")
        self.assertEqual(stale[q]["status"], "stale")
        self.assertIn(f"rerun calc {q.removeprefix('calc:')}", protocol.stale_line(stale[q]))
        readers = {n for n, e in self.N.items() if e["kind"] == "question" and k in e["uses"]}
        self.assertTrue(readers <= set(stale))


if __name__ == "__main__":
    unittest.main()
