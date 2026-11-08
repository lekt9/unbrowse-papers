# /// script
# requires-python = ">=3.11"
# dependencies = ["markdown>=3.5"]
# [tool.uv]
# exclude-newer = "2026-11-04T00:00:00Z"  # resolve as of this date, so reruns get the same versions
# ///
"""Build and check the protocol spec from one parameter file.

protocol/params.toml holds every protocol number once. Documents name a parameter as {{key}} (value and unit),
{{key:n}} (bare number), {{key:pct}} (a share as a percentage) or {{key:status}}. Two generated blocks:
{{params-table}} (every parameter, its status and source) and {{lean-table}} (parameters and the Lean names that use
them).

    python3 -I tools/protocol.py check            spec checks (no dependencies; Python 3.11+ for tomllib)
    python3 -I tools/protocol.py fill IN OUT      fill placeholders in any text file
    uv run tools/protocol.py build                protocol/build/spec.md, spec.html and graph.md (needs `markdown`)
    python3 -I tools/protocol.py graph deps R6.27         what R6.27 relies on, transitively, with depth (--depth N)
    python3 -I tools/protocol.py graph dependents R6.27   what relies on R6.27
    python3 -I tools/protocol.py graph stale              nodes to review since protocol/graph.lock, and why
    python3 -I tools/protocol.py graph review NODE...     record nodes (globs allowed) as reviewed in the lock
    python3 -I tools/protocol.py graph lock               write the whole lock (first run only; --force to redo)
    python3 -I tools/protocol.py graph md                 protocol/build/graph.md: each rule, its uses and dependents

check fails on:
  - a placeholder that names no parameter, or a parameter the spec never uses;
  - a bare number in normative text (outside placeholders, code, section references, dates and rule ids);
  - a Lean name (in `lean`, or cited in the spec text) that formal/*.lean does not define;
  - a calc/params.toml default that disagrees with the parameter, unless the entry says why in `calc_note`
    (those are listed as known drift, not failures).
check warns (and, with --strict-graph or GRAPH_STALE_FAILS, fails) on graph nodes whose dependencies changed since
they were last reviewed, and warns on a reference (a rule id, or an Assumes: entry) that nothing defines.
"""
import argparse
import difflib
import fnmatch
import functools
import hashlib
import html
import json
import os
import pathlib
import re
import sys
import tomllib

REPO = pathlib.Path(__file__).resolve().parent.parent
PARAMS = REPO / "protocol" / "params.toml"
SPEC_DIR = REPO / "protocol" / "spec"
BUILD = REPO / "protocol" / "build"
CALC = REPO / "calc" / "params.toml"
FORMAL = REPO / "formal"
LEAN_NS = {"Unb": "UnbEconomy.lean", "UnbLaunch": "UnbLaunch.lean", "UnbSeats": "UnbSeats.lean",
           "UnbDesign": "UnbDesign.lean", "UnbShare": "UnbShare.lean", "UnbContest": "UnbContest.lean",
           "UnbPool": "UnbPool.lean", "UnbVerify": "UnbVerify.lean"}
STATUSES = {"constant", "launch", "proposed", "open", "client"}
UNITS = {"UNB", "USDC", "share", "count", "epochs", "months", "hours", "minutes", "blocks", "bps", "ratio", "text"}
PH = re.compile(r"\{\{\s*([a-z0-9_.-]+)(?::([a-z]+))?\s*\}\}")
# a Lean name cited in prose, e.g. UnbSeats.capture_bound; built from LEAN_NS so a new namespace is checked too
LEAN_CITE = re.compile(r"\b(" + "|".join(sorted(LEAN_NS, key=len, reverse=True)) + r")\.(?!lean\b)([A-Za-z_][\w']*)")


class PlaceholderError(ValueError):
    """A {{key}} placeholder that names no parameter, or a format mode the parameter's unit does not allow."""


def rel(path: str | pathlib.Path) -> str:
    """A path relative to the repo root, as error messages print it."""
    return str(pathlib.Path(path).relative_to(REPO))


def read(path: str | pathlib.Path) -> str:
    return pathlib.Path(path).read_text(encoding="utf-8")


def load() -> dict:
    """protocol/params.toml as a flat dict: 'section.key' -> its entry (v, unit, status, since, src, desc, ...)."""
    with open(PARAMS, "rb") as fh:
        raw = tomllib.load(fh)
    P = {}
    for sec, entries in raw.items():
        for k, e in entries.items():
            P[f"{sec}.{k}"] = e
    return P


def num(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return str(v)
    if float(v).is_integer():
        return f"{int(v):,}"
    s = f"{v:,.6f}".rstrip("0").rstrip(".")
    return s


def pct(v):
    p = v * 100
    return (f"{p:.0f}" if abs(p - round(p)) < 1e-9 else f"{p:g}") + "%"


def fmt(P, key, mode=None):
    e = P[key]
    v, u = e["v"], e["unit"]
    if mode == "n":
        return num(v)
    if mode == "pct":
        if u not in ("share", "ratio"):
            raise PlaceholderError(f"{key}: pct on unit {u}")
        return pct(v)
    if mode == "status":
        return e["status"]
    if mode not in (None, ""):
        raise PlaceholderError(f"{key}: unknown mode {mode}")
    if isinstance(v, str):
        return v
    if u == "share":
        return pct(v)
    if u == "USDC":
        return "$" + (f"{v:,.2f}" if abs(v * 100 - round(v * 100)) < 1e-9 else num(v))
    if u == "UNB":
        return f"{num(v)} UNB"
    if u in ("count", "ratio", "bps"):
        return num(v)
    unit = u[:-1] if v == 1 and u.endswith("s") else u
    return f"{num(v)} {unit}"


def params_table(P):
    rows = ["| Parameter | Value | Status | Since | Decided in | What it is |", "|---|---|---|---|---|---|"]
    for k, e in P.items():
        rows.append(f"| `{k}` | {fmt(P, k)} | {e['status']} | {e['since']} | spec {e['src']} | {e['desc']} |")
    return "\n".join(rows)


def lean_table(P):
    rows = ["| Parameter | Lean |", "|---|---|"]
    for k, e in P.items():
        if e.get("lean"):
            rows.append(f"| `{k}` | " + ", ".join(f"`{n}`" for n in e["lean"]) + " |")
    return "\n".join(rows)


def open_table(P):
    rows = ["| Parameter | What it is | Decided in |", "|---|---|---|"]
    for k, e in P.items():
        if e["status"] == "open":
            v = "" if isinstance(e["v"], str) else f" (candidate: {fmt(P, k)})"
            rows.append(f"| `{k}` | {e['desc']}{v} | spec {e['src']} |")
    return "\n".join(rows)


def fill(P, text, used=None):
    """Replace every placeholder in `text`; record the keys used in `used`. Raises PlaceholderError."""
    text = (text.replace("{{params-table}}", params_table(P)).replace("{{lean-table}}", lean_table(P))
            .replace("{{open-table}}", open_table(P)))

    def sub(m):
        key, mode = m.group(1), m.group(2)
        if key not in P:
            raise PlaceholderError(f"names unknown parameter '{key}'")
        if used is not None:
            used.add(key)
        return fmt(P, key, mode)
    return PH.sub(sub, text)


def spec_files() -> list[pathlib.Path]:
    if not SPEC_DIR.is_dir():
        return []
    return sorted(f for f in SPEC_DIR.iterdir() if f.suffix == ".md")


# ---- lint: bare numbers in normative text ---------------------------------------------------------------------------
STRIP = [
    re.compile(r"```.*?```", re.S),                    # fenced code
    re.compile(r"`[^`\n]*`"),                          # code spans: formulas, names
    re.compile(r"<!--.*?-->", re.S),                   # comments
    PH,                                                # placeholders
    re.compile(r"\{\{(params|lean|open)-table\}\}"),
    re.compile(r"\]\([^)]*\)"),                        # link targets
    re.compile(r"https?://\S+"),
    re.compile(r"§\s?[A-Z]?\d+(\.\d+)*[a-z]?"),        # section references
    re.compile(r"\b(?:R|A|L|T|S|C|M|D|Q|H|B|E|P)\d+(?:\.\d+)*\b"),   # rule, annex, test and mechanism ids
    re.compile(r"\b\d{4}-\d{2}-\d{2}\b"),              # ISO dates
    re.compile(r"\b\d{1,2} (?:January|February|March|April|May|June|July|August|September|October|November|December) \d{4}\b"),
    re.compile(r"\bitems? \d+(?:\s*(?:and|to|–|-)\s*\d+)?\b"),   # "item 3" in decision citations
    re.compile(r"\bDrafts? \d+(?:\s*(?:and|to|–|-)\s*\d+)?\b"),   # document versions
    re.compile(r"\b(?:ERC|EIP|RFC)[- ]\d+\b"),
    re.compile(r"\b[A-Za-z]+\d+[A-Za-z0-9]*\b"),       # identifiers like C16, sha256, x402
]
HEADING_NUM = re.compile(r"^(#+\s+)[\d.]+\s", re.M)
LIST_NUM = re.compile(r"^(\s*)\d+\.\s", re.M)
TABLE_SEP = re.compile(r"^\|[-|: ]+\|$", re.M)


def lint(path, text):
    bad = []
    t = HEADING_NUM.sub(r"\1", text)
    t = LIST_NUM.sub(r"\1", t)
    t = TABLE_SEP.sub("", t)
    for r in STRIP:
        t = r.sub(" ", t)
    for i, line in enumerate(t.split("\n"), 1):
        for m in re.finditer(r"(?<![\w.])\d[\d,.]*%?", line):
            bad.append(f"{rel(path)}:{i}: bare number '{m.group(0)}' (use a {{{{param}}}}, or code for a formula)")
    return bad


# ---- Lean and calc cross-checks -------------------------------------------------------------------------------------
@functools.lru_cache(maxsize=None)
def lean_source(f: str) -> str:
    return read(FORMAL / f)


# a declaration ends at the next line that starts in column 0 and is not a pattern-match arm
LEAN_DECL_END = re.compile(r"^(?![ \t|]|$)", re.M)


def lean_decl(name) -> str | None:
    """The source of a Lean declaration (from its keyword to the next top-level line), or None if formal/ lacks it."""
    ns, _, short = name.rpartition(".")
    f = LEAN_NS.get(ns)
    if not f:
        return None
    src = lean_source(f)
    m = re.search(rf"^(?:private\s+)?(?:noncomputable\s+)?(?:theorem|def|lemma|abbrev|structure|inductive)\s+{re.escape(short)}\b",
                  src, re.M)
    if not m:
        return None
    nl = src.find("\n", m.end())
    end = LEAN_DECL_END.search(src, len(src) if nl < 0 else nl + 1)
    return src[m.start():end.start() if end else len(src)]


def lean_defined(name):
    return lean_decl(name) is not None


def calc_value(calc, key):
    sec, _, k = key.partition(".")
    return calc.get(sec, {}).get(k, {}).get("v")


def same(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return abs(a - b) <= 1e-9 * max(1.0, abs(a))
    return a == b


def check_params(P) -> list[str]:
    """Every entry has its fields, a known status and unit, a share in [0, 1], and Lean names formal/ defines."""
    errs = []
    for k, e in P.items():
        for f in ("v", "unit", "status", "since", "src", "desc"):
            if f not in e:
                errs.append(f"params: {k} lacks '{f}'")
        if e.get("status") not in STATUSES:
            errs.append(f"params: {k} status '{e.get('status')}' not in {sorted(STATUSES)}")
        if e.get("unit") not in UNITS:
            errs.append(f"params: {k} unit '{e.get('unit')}' not in {sorted(UNITS)}")
        if e.get("unit") == "share" and isinstance(e.get("v"), (int, float)) and not 0 <= e["v"] <= 1:
            errs.append(f"params: {k} is a share outside [0, 1]")
        if e.get("v") == "not set" and e.get("status") != "open":
            errs.append(f"params: {k} has no value but is not 'open'")
        if isinstance(e.get("v"), str) and e.get("v") != "not set" and e.get("unit") != "text":
            errs.append(f"params: {k} has a text value but unit '{e.get('unit')}'")
        for n in e.get("lean", []):
            if not lean_defined(n):
                errs.append(f"lean: {k} names {n}, not defined in formal/")
    return errs


def check_sums(P) -> list[str]:
    """The sums and orderings the rules require."""
    errs = []
    s = sum(P[f"fees.{x}"]["v"] for x in ("contributor", "website", "server", "burn", "platform"))
    if not same(s, 1.0):
        errs.append(f"params: detail-fee split sums to {s}")
    s = sum(P[f"fees.{x}"]["v"] for x in ("skill_author", "skill_burn", "skill_platform"))
    if not same(s, 1.0):
        errs.append(f"params: skill split sums to {s}")
    # spec §80: the burn and platform shares come out of the builder's part of a bounty stake (R8.9)
    if P["bounty.burn"]["v"] + P["bounty.platform"]["v"] > P["bounty.builder_share"]["v"] + 1e-12:
        errs.append("params: bounty burn + platform exceed the builder's part (R8.9)")
    if not (0 < P["bounty.builder_share"]["v"] <= 1):
        errs.append("params: bounty.builder_share must be in (0, 1]")
    s = sum(P[f"allocation.{x}"]["v"] for x in ("reserve", "treasury_1", "treasury_2", "team", "public_pool", "airdrop"))
    if not same(s, 1.0):
        errs.append(f"params: allocation sums to {s}")
    if P["allocation.airdrop"]["v"] != 0:
        errs.append("params: allocation.airdrop must be 0 (spec §68.2 item 4)")
    if not (P["vesting.lock_short"]["v"] < P["vesting.lock_long"]["v"]):
        errs.append("params: vesting.lock_short must be shorter than vesting.lock_long")
    return errs


def check_calc(P) -> tuple[list[str], list[str]]:
    """calc/params.toml against the protocol: (errors, known drift notes). A difference is an error unless the
    protocol entry explains it in `calc_note`."""
    errs, notes = [], []
    with open(CALC, "rb") as fh:
        calc = tomllib.load(fh)
    split = "/".join(f"{round(P[f'fees.{x}']['v'] * 100)}" for x in ("contributor", "website", "burn", "platform", "server"))
    if calc_value(calc, "fees.split") != split:
        errs.append(f"calc: fees.split is {calc_value(calc, 'fees.split')}, protocol {split}")
    for k, e in P.items():
        ck = e.get("calc")
        if not ck:
            continue
        cv = calc_value(calc, ck)
        if cv is None:
            errs.append(f"calc: {k} maps to {ck}, which calc/params.toml lacks")
        elif not same(cv, e["v"]):
            (notes if e.get("calc_note") else errs).append(
                f"calc: {ck} = {cv}, protocol {k} = {e['v']}" + (f"  [known: {e['calc_note']}]" if e.get("calc_note") else ""))
        elif e.get("calc_note"):
            errs.append(f"calc: {k} has calc_note but calc now agrees; remove the note")
    return errs, notes


def check_lean_cites(where: str, text: str) -> list[str]:
    """Lean names cited in prose that formal/ does not define."""
    return [f"lean: {where} cites {m.group(1)}.{m.group(2)}, not defined in formal/" for m in LEAN_CITE.finditer(text)
            if not lean_defined(f"{m.group(1)}.{m.group(2)}")]


def check_spec(P: dict, files: list[pathlib.Path]) -> list[str]:
    """Spec files: placeholders resolve, no bare numbers, Lean citations exist, every parameter is named by a rule."""
    errs, used = [], set()
    if not files:
        errs.append("spec: protocol/spec/*.md not found")
    for f in files:
        text = read(f)
        try:
            fill(P, text, used)
        except PlaceholderError as ex:
            errs.append(f"spec: {rel(f)}: {ex}")
        errs += lint(f, text)
        errs += check_lean_cites(rel(f), text)
    unused = sorted(set(P) - used)
    if files and unused:
        errs.append("spec: parameters the rules never name (the generated table doesn't count): " + ", ".join(unused))
    return errs


def paper_files() -> list[str]:
    pdir = REPO / "papers"
    return sorted(f.name for f in pdir.iterdir() if f.suffix == ".md" and f.name != "README.md") if pdir.is_dir() else []


def check_papers(P: dict, papers: list[str]) -> list[str]:
    """Papers: every placeholder resolves and every Lean citation exists (papers may state measured and modelled
    numbers, so no bare-number lint)."""
    errs = []
    for f in papers:
        text = read(REPO / "papers" / f)
        try:
            fill(P, text)
        except PlaceholderError as ex:
            errs.append(f"papers: {f}: {ex}")
        errs += check_lean_cites(f"papers/{f}", text)
    return errs


def check_merge_markers() -> tuple[list[str], list[str]]:
    """A merge that commits a file before resolving it leaves its markers behind, built copies included.
    Returns (errors, notes); a text file that cannot be read as UTF-8 is a note, so the scan never passes silently."""
    errs, notes = [], []
    for d, dirs, names in os.walk(REPO):
        dirs[:] = [x for x in dirs if x not in (".git", "archive", "node_modules", "__pycache__", ".lake")]
        for n in names:
            f = os.path.relpath(os.path.join(d, n), REPO)
            if not f.endswith((".md", ".html", ".toml", ".lean", ".py", ".tex", ".json")):
                continue
            try:
                body = read(REPO / f)
            except (OSError, UnicodeDecodeError) as ex:
                notes.append(f"merge scan skipped {f}: {type(ex).__name__}")
                continue
            if re.search(r"^(<{7} |>{7} )", body, re.M):
                errs.append(f"merge: {f} holds unresolved conflict markers")
    return errs, notes


# ---- dependency graph -----------------------------------------------------------------------------------------------
# Nodes: every rule (**R2.3**), every parameter, every Lean name the spec, papers or params.toml name, and every section
# of papers/*.md. Edges point from a node to what it relies on:
#   uses     a rule id cited in the text (ranges like R6.24–R6.29 expand), a {{param}}, a Lean name; and a Lean name
#            uses each parameter whose `lean` field lists it. A parameter's own `desc` cites rules only as
#            back-references, so parameters use nothing.
#   assumes  an `Assumes: R5.17, R3.12` line under a rule or paper section (step 2: none are written yet).
# Each node's hash covers its normalised text and the hashes of what it relies on, so a change re-hashes everything
# downstream. Rules that cite each other form cycles; each strongly connected component is hashed as one unit (its
# members' texts and internal edges, plus the hashes of what the component relies on), so a change to any member
# re-hashes all of them. protocol/graph.lock records, per node, the hashes of its text and of its dependencies as last
# reviewed; a node whose recorded dependency hashes differ is stale. Staleness flags prose for review and never edits it.
GRAPH_LOCK = REPO / "protocol" / "graph.lock"
GRAPH_MD = BUILD / "graph.md"
# Stale nodes are warnings in `check`. Lewis decides when they fail it: set this True (or run `check --strict-graph`).
GRAPH_STALE_FAILS = False
EDGE_KINDS = ("uses", "assumes")
RULE_DEF = re.compile(r"^\*\*(R\d+\.\d+[a-z]?)\*\*")
RULE_ID = r"R(\d+)\.(\d+)([a-z]?)"
RULE_CITE = re.compile(rf"\b{RULE_ID}(?:\s*(?:–|-|to)\s*{RULE_ID})?\b")
ASSUMES = re.compile(r"^[ \t]*[*_]{0,2}Assumes:[*_]{0,2}[ \t]*(.*?)[ \t]*$", re.M)
HEADING = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$")


def node_key(n: str):
    """Natural order: rules by chapter and number, then parameters, Lean names and paper sections."""
    m = re.fullmatch(RULE_ID, n)
    if m:
        return (0, int(m[1]), int(m[2]), m[3], "")
    kind = 3 if ".md#" in n else 2 if n.startswith("Unb") else 1
    return (kind, 0, 0, "", n)


def slug(heading: str) -> str:
    s = re.sub(r"[^\w\s-]", "", heading.lower())
    return re.sub(r"\s+", "-", s.strip())


def norm_text(text: str) -> str:
    return " ".join(re.sub(r"<!--.*?-->", " ", text, flags=re.S).split())


def _h(*parts: str) -> str:
    """sha256, cut to 64 bits: enough to detect a change, and it keeps the lock small. Not a security boundary."""
    return hashlib.sha256("\0".join(parts).encode("utf-8")).hexdigest()[:16]


def blocks(text: str):
    """Yield (line_no, heading or None, line) for each line, skipping headings inside fenced code."""
    fence = False
    for i, line in enumerate(text.split("\n"), 1):
        if line.lstrip().startswith("```"):
            fence = not fence
        m = None if fence else HEADING.match(line)
        yield i, (m.group(1) if m else None), line


def split_rules(name: str, text: str) -> list[tuple[str, int, str]]:
    """(rule id, line, text) for each **Rn.m** definition. A rule runs to the next rule, heading or *Informative.*"""
    out, cur = [], None
    for i, head, line in blocks(text):
        m = RULE_DEF.match(line)
        if m or head is not None or line.startswith("*Informative"):
            if cur:
                out.append((cur[0], cur[1], "\n".join(cur[2]).strip()))
            cur = (m.group(1), i, [line]) if m else None
        elif cur:
            cur[2].append(line)
    if cur:
        out.append((cur[0], cur[1], "\n".join(cur[2]).strip()))
    return out


def split_sections(name: str, text: str) -> list[tuple[str, int, str]]:
    """(name#slug, line, text) for each heading of a paper; a repeated heading gets -1, -2."""
    out, cur, seen = [], None, {}
    for i, head, line in blocks(text):
        if head is not None:
            if cur:
                out.append((cur[0], cur[1], "\n".join(cur[2]).strip()))
            s = slug(head)
            n = seen.get(s, 0)
            seen[s] = n + 1
            cur = (f"{name}#{s}" + (f"-{n}" if n else ""), i, [line])
        elif cur:
            cur[2].append(line)
    if cur:
        out.append((cur[0], cur[1], "\n".join(cur[2]).strip()))
    return out


def rule_refs(text: str, defined: dict[int, list]) -> set[str]:
    """Rule ids cited in `text`; a range R6.24–R6.29 (or 'R6.24 to R6.29') names every rule of the chapter between."""
    refs = set()
    for m in RULE_CITE.finditer(text):
        a = (int(m[1]), int(m[2]), m[3])
        refs.add(f"R{a[0]}.{a[1]}{a[2]}")
        if m[4]:
            b = (int(m[4]), int(m[5]), m[6])
            refs.add(f"R{b[0]}.{b[1]}{b[2]}")
            if a[0] == b[0]:
                refs |= {f"R{c}.{n}{s}" for c, n, s in defined.get(a[0], []) if a[1:] <= (n, s) <= b[1:]}
    return refs


def text_refs(P: dict, text: str, defined: dict[int, list]) -> set[str]:
    """What a block of text uses: rule ids, parameters (and the generated tables' parameters), Lean names."""
    refs = rule_refs(text, defined) | {m.group(1) for m in PH.finditer(text)}
    refs |= {f"{m.group(1)}.{m.group(2)}" for m in LEAN_CITE.finditer(text)}
    if "{{params-table}}" in text:
        refs |= set(P)
    if "{{lean-table}}" in text:
        refs |= {k for k, e in P.items() if e.get("lean")}
    if "{{open-table}}" in text:
        refs |= {k for k, e in P.items() if e["status"] == "open"}
    return refs


def assumes_refs(text: str, defined: dict[int, list]) -> set[str]:
    """Ids on `Assumes:` lines: rules (and ranges), parameters, Lean names or paper sections, comma-separated."""
    refs = set()
    for m in ASSUMES.finditer(text):
        for item in (x.strip(" `.") for x in m.group(1).split(",")):
            if item:
                refs |= rule_refs(item, defined) or {item}
    return refs


def graph_nodes(P: dict | None = None, spec: list[tuple[str, str]] | None = None,
                papers: list[tuple[str, str]] | None = None) -> dict:
    """Every node: id -> {kind, where, text, uses, assumes, dangling}. `spec` and `papers` are (name, text) pairs and
    default to the repository's files; tests pass edited copies."""
    P = load() if P is None else P
    spec = [(rel(f), read(f)) for f in spec_files()] if spec is None else spec
    papers = [(f, read(REPO / "papers" / f)) for f in paper_files()] if papers is None else papers
    texts = []                                            # (id, kind, where, text)
    for name, text in spec:
        texts += [(r, "rule", f"{name}:{i}", t) for r, i, t in split_rules(name, text)]
    for name, text in papers:
        texts += [(s, "section", f"papers/{name}:{i}", t) for s, i, t in split_sections(name, text)]
    defined: dict[int, list] = {}
    for n, kind, _, _ in texts:
        if kind == "rule":
            m = re.fullmatch(RULE_ID, n)
            defined.setdefault(int(m[1]), []).append((int(m[1]), int(m[2]), m[3]))
    nodes = {}
    for k, e in P.items():
        nodes[k] = {"kind": "param", "where": f"protocol/params.toml [{k}]", "uses": set(), "assumes": set(),
                    "text": json.dumps(e, sort_keys=True, ensure_ascii=False, default=str)}
    lean_users: dict[str, set] = {}
    for k, e in P.items():
        for n in e.get("lean", []):
            lean_users.setdefault(n, set()).add(k)
    for n, kind, where, text in texts:
        if n in nodes:
            nodes[n].setdefault("duplicates", []).append(where)
            continue
        body = ASSUMES.sub("", text)
        nodes[n] = {"kind": kind, "where": where, "text": text, "uses": text_refs(P, body, defined) - {n},
                    "assumes": assumes_refs(text, defined) - {n}}
    cited = set(lean_users)
    for e in nodes.values():
        cited |= {d for k in EDGE_KINDS for d in e[k] if LEAN_CITE.fullmatch(d)}
    for n in cited:
        src = lean_decl(n)
        if src is not None:
            nodes[n] = {"kind": "lean", "where": f"formal/{LEAN_NS[n.rpartition('.')[0]]}", "text": src,
                        "uses": lean_users.get(n, set()), "assumes": set()}
    for e in nodes.values():
        e["dangling"] = sorted({d for k in EDGE_KINDS for d in e[k] if d not in nodes}, key=node_key)
        for k in EDGE_KINDS:
            e[k] = {d for d in e[k] if d in nodes}
    return nodes


def graph_sccs(nodes: dict) -> list[list[str]]:
    """Strongly connected components over both edge kinds (iterative Tarjan), each component after everything it
    relies on."""
    index, low, on, stack, out = {}, {}, set(), [], []
    deps = {n: sorted(e["uses"] | e["assumes"], key=node_key) for n, e in nodes.items()}

    def visit(v):
        index[v] = low[v] = len(index)
        stack.append(v)
        on.add(v)
        return (v, iter(deps[v]))
    for root in sorted(nodes, key=node_key):
        if root in index:
            continue
        work = [visit(root)]
        while work:
            v, it = work[-1]
            for w in it:
                if w not in index:
                    work.append(visit(w))
                    break
                if w in on:
                    low[v] = min(low[v], index[w])
            else:
                work.pop()
                if work:
                    low[work[-1][0]] = min(low[work[-1][0]], low[v])
                if low[v] == index[v]:
                    comp = []
                    while True:
                        w = stack.pop()
                        on.discard(w)
                        comp.append(w)
                        if w == v:
                            break
                    out.append(sorted(comp, key=node_key))
    return out


def graph(nodes: dict | None = None) -> dict:
    """The graph with hashes: {nodes, sccs, text: id -> hash of own text, hash: id -> Merkle hash}."""
    nodes = graph_nodes() if nodes is None else nodes
    sccs = graph_sccs(nodes)
    text = {n: _h(e["kind"], n, norm_text(e["text"])) for n, e in nodes.items()}
    H = {}
    for comp in sccs:
        members = set(comp)
        ext = sorted(f"{k}:{d}:{H[d]}" for m in comp for k in EDGE_KINDS for d in nodes[m][k] if d not in members)
        if len(comp) == 1:
            H[comp[0]] = _h("node", text[comp[0]], *ext)
            continue
        inner = [f"{m}:{text[m]}:" + ",".join(sorted(f"{k}:{d}" for k in EDGE_KINDS for d in nodes[m][k] if d in members))
                 for m in comp]
        unit = _h("scc", *inner, "|", *ext)
        for m in comp:
            H[m] = _h("member", m, unit)
    return {"nodes": nodes, "sccs": sccs, "text": text, "hash": H}


def lock_entry(G: dict, n: str) -> dict:
    e = G["nodes"][n]
    entry = {"kind": e["kind"], "text": G["text"][n], "hash": G["hash"][n]}
    for k in EDGE_KINDS:
        if e[k]:
            entry[k] = {d: G["hash"][d] for d in sorted(e[k], key=node_key)}
    return entry


def lock_load(path: pathlib.Path = GRAPH_LOCK) -> dict | None:
    if not path.exists():
        return None
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def lock_dump(lock: dict, path: pathlib.Path = GRAPH_LOCK) -> None:
    """JSON with one line per node, in natural order, so a review changes only the lines of the nodes it records."""
    about = ("Hashes of each node's text and of its dependencies as last reviewed. Written by tools/protocol.py "
             "graph review and graph lock; never edit by hand.")
    rows = [f"  {json.dumps(n)}: {json.dumps(lock['nodes'][n], ensure_ascii=False)}"
            for n in sorted(lock["nodes"], key=node_key)]
    path.write_text("{\n" + f' "about": {json.dumps(about)},\n "format": 1,\n "nodes": {{\n' + ",\n".join(rows)
                    + "\n }\n}\n", encoding="utf-8")


def graph_lock(G: dict) -> dict:
    return {"nodes": {n: lock_entry(G, n) for n in G["nodes"]}}


def graph_review(G: dict, lock: dict, ids: list[str]) -> list[str]:
    """Re-record the nodes matching `ids` (globs allowed) as reviewed; a node gone from the graph leaves the lock.
    Returns the ids recorded; raises KeyError on a pattern that matches nothing."""
    done = []
    for pat in ids:
        hit = [n for n in (set(G["nodes"]) | set(lock["nodes"])) if fnmatch.fnmatchcase(n, pat)]
        if not hit:
            raise KeyError(pat)
        for n in sorted(hit, key=node_key):
            if n in G["nodes"]:
                lock["nodes"][n] = lock_entry(G, n)
            else:
                lock["nodes"].pop(n, None)
            done.append(n)
    return done


def graph_stale(G: dict, lock: dict) -> list[dict]:
    """Nodes that need review: {id, status, because}. status is 'new' (not in the lock), 'removed' (in the lock only),
    'changed' (its own text changed) or 'stale' (a dependency's hash changed). `because` lists (dependency, edge kind,
    the changed or new nodes upstream that explain it)."""
    nodes, H, T, rec = G["nodes"], G["hash"], G["text"], lock["nodes"]
    edited = {n for n in nodes if n not in rec or rec[n].get("text") != T[n]}
    roots: dict[str, set] = {}                            # changed or new nodes at or upstream of each node
    for comp in G["sccs"]:
        r = {m for m in comp if m in edited}
        for m in comp:
            for k in EDGE_KINDS:
                for d in nodes[m][k]:
                    r |= roots.get(d, set())
        for m in comp:
            roots[m] = r
    out = []
    for n in sorted(set(nodes) | set(rec), key=node_key):
        if n not in nodes:
            out.append({"id": n, "status": "removed", "because": []})
            continue
        if n not in rec:
            out.append({"id": n, "status": "new", "because": []})
            continue
        because = []
        for k in EDGE_KINDS:
            cur, old = {d: H[d] for d in nodes[n][k]}, rec[n].get(k, {})
            for d in sorted(set(cur) | set(old), key=node_key):
                if cur.get(d) == old.get(d):
                    continue
                if n in edited and (d not in cur or d not in old):
                    continue                              # the node's own edit added or dropped the edge
                why = sorted(roots.get(d, set()) - {n}, key=node_key) if d in nodes else [d]
                if d in nodes and roots.get(d) and not why:
                    continue                              # only the node's own edit, through a cycle
                because.append((d, k, why))
        if n in edited:
            out.append({"id": n, "status": "changed", "because": because})
        elif because:
            out.append({"id": n, "status": "stale", "because": because})
    return out


def stale_line(s: dict, most: int = 5) -> str:
    """One line: the node, then each edited node upstream, reached directly or through the dependencies listed."""
    if s["status"] in ("new", "removed"):
        return f"{s['id']}: {s['status']} since the lock"
    groups: dict[tuple, list] = {}                        # edited nodes upstream -> [directly?, dependencies via]
    for d, k, why in s["because"]:
        g = groups.setdefault(tuple(why or [d]), [False, []])
        if not why or why == [d]:
            g[0] = True
        else:
            g[1].append(d + (f" ({k})" if k != "uses" else ""))
    parts = ["its own text changed"] if s["status"] == "changed" else []
    for roots, (direct, via) in groups.items():
        more = f" and {len(via) - most} more" if len(via) > most else ""
        how = ", via " + ", ".join(via[:most]) + more if via else ""
        parts.append(f"{', '.join(roots)} changed" + (", directly and" + how[1:] if direct and via else how))
    return f"{s['id']}: " + "; ".join(parts)


def graph_walk(G: dict, start: str, down: bool, depth: int | None = None) -> list[tuple[int, str, str]]:
    """Breadth-first (depth, id, edge kind) from `start`: what it relies on (down=False) or what relies on it."""
    cache = G.setdefault("adj", {})
    if down not in cache:
        adj: dict[str, list] = {n: [] for n in G["nodes"]}
        for n, e in G["nodes"].items():
            for k in EDGE_KINDS:
                for d in e[k]:
                    (adj[d] if down else adj[n]).append((n if down else d, k))
        cache[down] = {n: sorted(v, key=lambda x: node_key(x[0])) for n, v in adj.items()}
    adj = cache[down]
    seen, out, frontier, level = {start}, [], [start], 0
    while frontier and (depth is None or level < depth):
        level += 1
        nxt = []
        for v in frontier:
            for w, k in adj[v]:
                if w not in seen:
                    seen.add(w)
                    out.append((level, w, k))
                    nxt.append(w)
        frontier = nxt
    return out


def graph_summary(G: dict) -> dict:
    nodes = G["nodes"]
    kinds: dict[str, int] = {}
    for e in nodes.values():
        kinds[e["kind"]] = kinds.get(e["kind"], 0) + 1
    edges = {k: sum(len(e[k]) for e in nodes.values()) for k in EDGE_KINDS}
    cited = {d for e in nodes.values() for k in EDGE_KINDS for d in e[k]}
    rules = [n for n in nodes if nodes[n]["kind"] == "rule"]
    return {"kinds": kinds, "edges": edges,
            "cycles": sorted((c for c in G["sccs"] if len(c) > 1), key=lambda c: (-len(c), node_key(c[0]))),
            "dangling": sorted(((n, d) for n, e in nodes.items() for d in e["dangling"]), key=lambda x: node_key(x[0])),
            "uncited": sorted((n for n in rules if n not in cited), key=node_key),
            "duplicates": sorted((n, e["duplicates"]) for n, e in nodes.items() if e.get("duplicates"))}


def graph_md(G: dict) -> str:
    """protocol/build/graph.md: each rule with what it uses and what uses it."""
    nodes, S = G["nodes"], graph_summary(G)
    used_by: dict[str, dict] = {n: {k: set() for k in EDGE_KINDS} for n in nodes}
    for n, e in nodes.items():
        for k in EDGE_KINDS:
            for d in e[k]:
                used_by[d][k].add(n)
    reach = {n: len(graph_walk(G, n, down=True)) for n in nodes}

    def ref(n):
        return f"[{n}](#{anchor(n)})" if nodes.get(n, {}).get("kind") == "rule" else f"`{n}`"

    def anchor(n):                                        # explicit: heading slugs collide (R1.11 and R11.1)
        return n.lower().replace(".", "-")

    def refs(xs):
        return ", ".join(ref(x) for x in sorted(xs, key=node_key)) or "none"
    lines = ["# Rule dependency graph", "",
             "Generated by `tools/protocol.py graph md` from the spec, params.toml, formal/ and papers/; do not edit. "
             "Uses: what a rule cites (rules, parameters, Lean names). Used by: what cites it. Reach: how many nodes "
             "depend on it, directly or not. `tools/protocol.py graph stale` lists what needs review after a change.", "",
             "Nodes: " + ", ".join(f"{v} {k}s" for k, v in sorted(S["kinds"].items())) + ". Edges: "
             + ", ".join(f"{v} {k}" for k, v in S["edges"].items()) + ".", ""]
    top = sorted((n for n in nodes if nodes[n]["kind"] == "rule"), key=lambda n: (-reach[n], node_key(n)))[:15]
    lines += ["## Most depended on", "", "| Rule | Reach | Direct |", "|---|---|---|"]
    lines += [f"| {ref(n)} | {reach[n]} | {sum(len(v) for v in used_by[n].values())} |" for n in top]
    lines += ["", "## Cycles", "", "Rules that cite each other, hashed as one unit. A change to any member flags all of them.", ""]
    lines += [f"- {len(c)}: " + refs(c) for c in S["cycles"]] or ["none"]
    lines += ["", "## Dangling references", ""]
    lines += [f"- {ref(n)} cites `{d}`, which nothing defines" for n, d in S["dangling"]] or ["none"]
    lines += ["", "## Rules nothing cites", "", refs(S["uncited"]), ""]
    chapter = None
    for n in sorted((n for n in nodes if nodes[n]["kind"] == "rule"), key=node_key):
        e = nodes[n]
        f = e["where"].rpartition(":")[0]
        if f != chapter:
            chapter = f
            lines += [f"## {pathlib.Path(f).name}", ""]
        first = norm_text(RULE_DEF.sub("", e["text"]))
        lines += [f'### <a id="{anchor(n)}"></a>{n}', "", (first[:160] + "…") if len(first) > 160 else first, "",
                  f"- Uses: {refs(e['uses'])}"]
        if e["assumes"]:
            lines.append(f"- Assumes: {refs(e['assumes'])}")
        lines.append(f"- Used by: {refs(used_by[n]['uses'])}")
        if used_by[n]["assumes"]:
            lines.append(f"- Assumed by: {refs(used_by[n]['assumes'])}")
        lines += [f"- Reach: {reach[n]}", ""]
    return "\n".join(lines)


def graph_check(strict: bool) -> tuple[list[str], list[str]]:
    """For `check`: (errors, warnings). Stale nodes warn unless strict; dangling references always warn."""
    G = graph()
    lock = lock_load()
    S = graph_summary(G)
    warns = [f"GRAPH dangling: {n} cites {d}, which nothing defines" for n, d in S["dangling"]]
    warns += [f"GRAPH duplicate: {n} is defined again at {', '.join(w)}" for n, w in S["duplicates"]]
    if lock is None:
        return [], warns + [f"GRAPH no {rel(GRAPH_LOCK)}: run `tools/protocol.py graph lock`"]
    stale = [f"GRAPH stale {stale_line(s)}" for s in graph_stale(G, lock)]
    if strict:
        return stale, warns
    return [], warns + stale + ([f"GRAPH {len(stale)} nodes to review: `tools/protocol.py graph stale`, then "
                                  "`graph review NODE...`"] if stale else [])


def graph_cli(args) -> int:
    G = graph()

    def known(n):
        if n in G["nodes"]:
            return True
        near = difflib.get_close_matches(n, list(G["nodes"]), n=3)
        print(f"protocol.py graph: no node '{n}'" + (f"; did you mean {', '.join(near)}?" if near else ""), file=sys.stderr)
        return False
    if args.graph_cmd in ("deps", "dependents"):
        if not known(args.node):
            return 1
        walk = graph_walk(G, args.node, down=args.graph_cmd == "dependents", depth=args.depth)
        word = "relies on" if args.graph_cmd == "deps" else "is relied on by"
        print(f"{args.node} ({G['nodes'][args.node]['kind']}, {G['nodes'][args.node]['where']}) {word} {len(walk)} nodes")
        for d, n, k in walk:
            print(f"  {d:>2}  {n}  [{G['nodes'][n]['kind']}" + ("" if k == "uses" else f", {k}") + "]")
        return 0
    if args.graph_cmd == "md":
        BUILD.mkdir(parents=True, exist_ok=True)
        GRAPH_MD.write_text(graph_md(G) + "\n", encoding="utf-8")
        print(f"built {rel(GRAPH_MD)}")
        return 0
    if args.graph_cmd == "lock":
        if GRAPH_LOCK.exists() and not args.force:
            print(f"protocol.py graph lock: {rel(GRAPH_LOCK)} exists; rewriting it marks every node reviewed. "
                  "Use `graph review NODE...`, or pass --force.", file=sys.stderr)
            return 1
        lock_dump(graph_lock(G))
        print(f"wrote {rel(GRAPH_LOCK)}: {len(G['nodes'])} nodes")
        return 0
    lock = lock_load()
    if lock is None:
        print(f"protocol.py graph: no {rel(GRAPH_LOCK)}; run `graph lock` first", file=sys.stderr)
        return 1
    if args.graph_cmd == "stale":
        stale = graph_stale(G, lock)
        for s in stale:
            print(stale_line(s))
        print(f"{len(stale)} nodes to review" if stale else "GRAPH_UP_TO_DATE")
        return 0
    try:
        done = graph_review(G, lock, args.nodes)
    except KeyError as ex:
        print(f"protocol.py graph review: nothing matches {ex}", file=sys.stderr)
        return 1
    lock_dump(lock)
    print(f"reviewed {len(done)}: {', '.join(done)}")
    return 0


def check(strict_graph: bool = GRAPH_STALE_FAILS) -> int:
    """Run every check; print PROTOCOL_CHECK_PASSED or the problems and PROTOCOL_CHECK_FAILED."""
    P = load()
    files, papers = spec_files(), paper_files()
    calc_errs, notes = check_calc(P)
    merge_errs, skipped = check_merge_markers()
    errs = check_params(P) + check_sums(P) + calc_errs + check_spec(P, files) + check_papers(P, papers) + merge_errs
    graph_errs, graph_warns = graph_check(strict_graph)
    errs += graph_errs
    for n in notes:
        print("KNOWN DRIFT " + n)
    for n in skipped:
        print("NOTE " + n)
    for n in graph_warns:
        print("WARNING " + n)
    if errs:
        print(f"\n{len(errs)} problems:")
        for e in errs:
            print("  " + e)
        print("PROTOCOL_CHECK_FAILED")
        return 1
    print(f"PROTOCOL_CHECK_PASSED: {len(P)} parameters, {len(files)} spec files, {len(papers)} papers, {len(notes)} known calc differences, "
          f"{len(graph_warns)} graph warnings")
    return 0


def build():
    import markdown  # lazy: check needs no dependencies
    P = load()
    BUILD.mkdir(parents=True, exist_ok=True)
    md = "\n\n".join(fill(P, read(f)) for f in spec_files())
    with open(BUILD / "spec.md", "w") as fh:
        fh.write(md)
    body = markdown.markdown(md, extensions=["tables", "fenced_code", "toc", "attr_list"])
    title = re.search(r"^# (.+)$", md, re.M)
    title = html.escape(title.group(1)) if title else "Unbrowse protocol"
    css_path = REPO / "protocol" / "spec.css"
    css = read(css_path) if css_path.exists() else ""
    with open(BUILD / "spec.html", "w") as fh:
        fh.write(f"<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><title>{title}</title>"
                 f"<link href=\"https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,300..700;1,8..60,300..700&family=JetBrains+Mono:wght@400;500&display=swap\" rel=\"stylesheet\">"
                 f"<style>{css}</style></head><body><main>{body}</main></body></html>\n")
    with open(GRAPH_MD, "w", encoding="utf-8") as fh:
        fh.write(graph_md(graph()) + "\n")
    print(f"built protocol/build/spec.md, spec.html, graph.md ({len(md.split())} words)")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tools/protocol.py", description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="spec checks; prints PROTOCOL_CHECK_PASSED")
    c.add_argument("--strict-graph", action="store_true", help="fail on stale graph nodes instead of warning")
    sub.add_parser("build", help="protocol/build/spec.md, spec.html and graph.md (needs `markdown`)")
    g = sub.add_parser("graph", help="the dependency graph over rules, parameters, Lean names and paper sections")
    gs = g.add_subparsers(dest="graph_cmd", required=True)
    for name, what in (("deps", "what NODE relies on, transitively"), ("dependents", "what relies on NODE, transitively")):
        d = gs.add_parser(name, help=what)
        d.add_argument("node")
        d.add_argument("--depth", type=int, default=None, help="stop after this many steps")
    gs.add_parser("stale", help="nodes whose dependencies changed since the lock, each with what changed")
    r = gs.add_parser("review", help="record NODEs (globs allowed, e.g. 'R6.*') as reviewed in protocol/graph.lock")
    r.add_argument("nodes", nargs="+")
    lk = gs.add_parser("lock", help="write the whole lock, marking every node reviewed (first run only)")
    lk.add_argument("--force", action="store_true", help="overwrite an existing lock")
    gs.add_parser("md", help="protocol/build/graph.md: each rule with its uses and dependents")
    f = sub.add_parser("fill", help="fill placeholders in any text file")
    f.add_argument("src")
    f.add_argument("out")
    args = ap.parse_args(argv)
    if args.cmd == "check":
        return check(args.strict_graph or GRAPH_STALE_FAILS)
    if args.cmd == "build":
        return build()
    if args.cmd == "graph":
        return graph_cli(args)
    try:
        text = fill(load(), read(args.src))
    except PlaceholderError as ex:
        print(f"protocol.py fill: {args.src}: {ex}", file=sys.stderr)
        return 1
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
