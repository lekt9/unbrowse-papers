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
The graph covers rules, parameters, the decisions in notes/unb-spec.md, every Lean declaration, the calculator's
parameters, questions and modules, and the papers' sections (see "dependency graph" below).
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
    # R4.1: the detail-fee split. There are no skill or execute splits (skills.none, execute.none), and a bounty
    # buys coins rather than splitting a stake (coin.bounty-launch), so those sums are gone with their parameters.
    s = sum(P[f"fees.{x}"]["v"] for x in ("contributor", "website", "server", "burn", "platform"))
    if not same(s, 1.0):
        errs.append(f"params: detail-fee split sums to {s}")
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
    # the calculator states the whole split as one string; a known difference is explained by fees.contributor's
    # calc_note (it has no `calc` key, so the loop below never reads that note)
    split = "/".join(f"{round(P[f'fees.{x}']['v'] * 100)}" for x in ("contributor", "website", "burn", "platform", "server"))
    note = P["fees.contributor"].get("calc_note")
    if calc_value(calc, "fees.split") != split:
        (notes if note else errs).append(f"calc: fees.split is {calc_value(calc, 'fees.split')}, protocol {split}"
                                         + (f"  [known: {note}]" if note else ""))
    elif note:
        errs.append("calc: fees.contributor has calc_note but calc's fees.split now agrees; remove the note")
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
# Nodes (kind):
#   rule         each **R2.3** in protocol/spec/*.md
#   param        each protocol/params.toml entry
#   decision     each numbered section of notes/unb-spec.md (§47.2), heading and text, its subsections included
#   lean         each theorem, lemma, def, abbrev, structure, inductive and class in formal/*.lean
#   calc-param   each calc/params.toml entry (its `cls` kept), as calc:fees.fee_usd
#   question     each calc question (@question in calc/questions/), as calc:V1
#   calc-module  each calc module a question's code reaches (calc/economy.py)
#   section      each heading of papers/*.md (whitepaper.md#5-selection-the-route-that-works-wins)
# Edges point from a node to what it relies on:
#   uses     rules: the rule ids (ranges like R6.24–R6.29 expand), {{params}} and Lean names the text cites; Lean: the
#            declarations its body names, and the parameters whose `lean` field lists it; questions: the calc params
#            they declare and their code names as strings, and the calc modules their code reaches; calc modules: the
#            modules they import and the parameter keys they name
#   assumes  an `Assumes: R5.17, R3.12` line under a rule or paper section (step 2: none are written yet)
#   decided  a parameter's `src` sections, and the `spec §N` a rule or calc param cites: the decision behind it
#   mirrors  a calc param that a protocol parameter's `calc` field names mirrors that parameter
#   cites    a question's `source`, ask and title: the rules, spec sections and Lean names they cite
# The spec narrative (notes/unb-spec.md) enters only as decision nodes; its prose is not read for citations.
# Each node's hash covers its normalised text and the hashes of what it relies on, so a change re-hashes everything
# downstream. Nodes that rely on each other form cycles; each strongly connected component is hashed as one unit (its
# members' texts and internal edges, plus the hashes of what the component relies on), so a change to any member
# re-hashes all of them. protocol/graph.lock records, per node, the hashes of its text and of its dependencies as last
# reviewed; a node whose recorded dependency hashes differ is stale. Staleness asks for a review, a proof run or a calc
# rerun; it never edits text or recomputes a value (AGENTS.md: a value derived from a changed token number is marked
# open, never recomputed).
GRAPH_LOCK = REPO / "protocol" / "graph.lock"
GRAPH_MD = BUILD / "graph.md"
NOTES = REPO / "notes" / "unb-spec.md"
# Stale nodes are warnings in `check`. Lewis decides when they fail it: set this True (or run `check --strict-graph`).
GRAPH_STALE_FAILS = False
EDGE_KINDS = ("uses", "assumes", "decided", "mirrors", "cites")
KINDS = ("rule", "param", "decision", "lean", "calc-param", "calc-module", "question", "section")
RULE_DEF = re.compile(r"^\*\*(R\d+\.\d+[a-z]?)\*\*")
RULE_ID = r"R(\d+)\.(\d+)([a-z]?)"
RULE_CITE = re.compile(rf"\b{RULE_ID}(?:\s*(?:–|-|to)\s*{RULE_ID})?\b")
ASSUMES = re.compile(r"^[ \t]*[*_]{0,2}Assumes:[*_]{0,2}[ \t]*(.*?)[ \t]*$", re.M)
HEADING = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$")
# what a stale node asks for
STALE_DO = {"rule": "review the rule", "section": "review the section", "decision": "review the decision",
            "param": "check the value against its decision; a token number changes only on Lewis's written word",
            "calc-param": "derived from a changed number: mark it open with its old value shown, never recompute it",
            "lean": "re-run the proof: sh formal/run_mc.sh", "question": "rerun calc {q}: python3 -I calc ask {q}",
            "calc-module": "rerun the questions that use it"}


def node_key(n: str):
    """Natural order: rules by chapter and number, then parameters, decisions, Lean names, calc params, calc modules,
    calc questions and paper sections."""
    m = re.fullmatch(RULE_ID, n)
    if m:
        return (0, int(m[1]), int(m[2]), m[3], "")
    if n.startswith("§"):
        nums = [int(x) for x in re.findall(r"\d+", n)] + [-1, -1]
        return (2, nums[0], nums[1], "".join(re.findall(r"[a-z]", n)), ".".join(f"{x:05d}" for x in nums[2:]))
    m = re.fullmatch(r"calc:([A-Z]+)(\d+)", n)
    if m:
        return (6, 0, 0, m[1], f"{int(m[2]):05d}")
    kind = (7 if ".md#" in n else 5 if n.startswith("calc/") else 4 if n.startswith("calc:")
            else 1 if CALC_KEY.match(n) else 3)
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


# ---- graph: decisions (notes/unb-spec.md §N) --------------------------------------------------------------------------
DECISION_HEAD = re.compile(r"^(#{2,4})\s+(\d+[a-z]?(?:\.\d+)*)\.?\s")
SEC_REF = re.compile(r"§\s?(\d+[a-z]?(?:\.\d+)*)")
OTHER_DOC = re.compile(r"\b(?:whitepaper|paper|papers|Annex|Draft|Table|README|arXiv|article)\b|\.md\b|/")


def decision_nodes(text: str) -> dict[str, tuple[int, str]]:
    """§N -> (line, heading and text with its subsections) for each numbered heading of notes/unb-spec.md. A number
    two headings share is one node holding both."""
    heads, lines = [], text.split("\n")
    for i, head, line in blocks(text):
        if head is not None:
            m = DECISION_HEAD.match(line)
            heads.append((i - 1, len(line) - len(line.lstrip("#")), m.group(2) if m else None))
    out: dict[str, tuple[int, str]] = {}
    for j, (i, level, num) in enumerate(heads):
        if num is None:
            continue
        end = next((k for k, lv, _ in heads[j + 1:] if lv <= level), len(lines))
        body = "\n".join(lines[i:end])
        key = f"§{num}"
        out[key] = (out[key][0], out[key][1] + "\n" + body) if key in out else (i + 1, body)
    return out


def sec_refs(text: str, spec_default: bool) -> set[str]:
    """§N references to notes/unb-spec.md. Text splits into clauses at ';' and parentheses; inside one, a § belongs to
    the last document named before it ('spec', or another such as 'whitepaper' or a file), else to the spec when
    `spec_default` holds (params.toml `src`, calc sources) and to nothing otherwise (rule text, which also cites the
    whitepaper's sections)."""
    out = set()
    for clause in re.split(r"[;()]", text):
        doc, pos = "spec" if spec_default else None, 0
        for m in SEC_REF.finditer(clause):
            before = clause[pos:m.start()]
            words = [(w.start(), "spec") for w in re.finditer(r"\bspec\b(?!/)", before)]
            words += [(w.start(), "other") for w in OTHER_DOC.finditer(before)]
            if words:
                doc = max(words)[1]
            if doc == "spec":
                out.add(m.group(1))
            pos = m.end()
    return out


def resolve_secs(nums: set[str], known: dict) -> set[str]:
    """§68.2.3 -> the nearest numbered heading that exists (§68.2, then §68); an unknown number stays, dangling."""
    out = set()
    for n in nums:
        parts = n.split(".")
        hit = next((f"§{'.'.join(parts[:k])}" for k in range(len(parts), 0, -1) if f"§{'.'.join(parts[:k])}" in known),
                   None)
        out.add(hit or f"§{n}")
    return out


# ---- graph: every Lean declaration -------------------------------------------------------------------------------------
LEAN_SPECIAL = re.compile(r'/-|-/|--|"')
LEAN_IN_COMMENT = re.compile(r"/-|-/")
LEAN_DECL = re.compile(r"^(?:@\[[^\]]*\]\s*)?(?:(?:private|protected|noncomputable|partial|unsafe)\s+)*"
                       r"(theorem|lemma|def|abbrev|structure|inductive|class)\s+([A-Za-z_][\w'.!?]*)")
LEAN_CONT = re.compile(r"^(?:[ \t|]|$|termination_by\b|decreasing_by\b|where\b|deriving\b)")
LEAN_IDENT = re.compile(r"(?<![\w'.])[A-Za-z_][\w'!?]*(?:\.[A-Za-z_][\w'!?]*)*")


def _blank(s: str) -> str:
    return re.sub(r"[^\n]", " ", s)


def lean_code(src: str) -> str:
    """Lean source with comments (nested block and line) blanked, and strings blanked except their {interpolations};
    line numbers are kept."""
    out, i, n, depth = [], 0, len(src), 0
    while i < n:
        m = (LEAN_IN_COMMENT if depth else LEAN_SPECIAL).search(src, i)
        if not m:
            out.append(_blank(src[i:]) if depth else src[i:])
            break
        j, tok = m.start(), m.group()
        if depth:
            out.append(_blank(src[i:m.end()]))
            depth += 1 if tok == "/-" else -1
            i = m.end()
            continue
        out.append(src[i:j])
        if tok == "/-":
            depth, i = 1, m.end()
            out.append("  ")
        elif tok == "--":
            k = src.find("\n", j)
            k = n if k < 0 else k
            out.append(_blank(src[j:k]))
            i = k
        elif tok == '"':
            k = j + 1
            while k < n and src[k] != '"':
                k += 2 if src[k] == "\\" else 1
            body = re.sub(r"\{([^{}\n]*)\}|[^\n]", lambda x: x.group(0) if x.group(1) is not None else " ", src[j + 1:k])
            out.append('"' + body + '"')
            i = k + 1
        else:
            out.append(tok)
            i = m.end()
    return "".join(out)


def lean_files() -> dict[str, str]:
    return {f.name: read(f) for f in sorted(FORMAL.glob("*.lean"))}


def lean_decls(files: dict[str, str]) -> dict[str, dict]:
    """Every top-level theorem, lemma, def, abbrev, structure, inductive and class: full name -> {file, line, decl,
    code, ns, opens}. The full name is the enclosing namespaces plus the declared name; a declaration outside any
    namespace is named after its file (UnbMonteCarlo.main), which is also how the spec cites one."""
    decls: dict[str, dict] = {}
    for f, src in files.items():
        stem, scopes, opens, pending, cur = f[:-len(".lean")], [], set(), set(), None
        for i, line in enumerate(lean_code(src).split("\n"), 1):
            if cur is not None and LEAN_CONT.match(line):
                cur["lines"].append(line)
                continue
            cur = None
            if not line.strip():
                continue
            if m := re.match(r"(namespace|section)\b\s*(\S*)", line):
                scopes.append((m.group(1), m.group(2)))
            elif re.match(r"end\b", line):
                if scopes:
                    scopes.pop()
            elif m := re.match(r"open\s+(.*?)(\s+in)?\s*$", line):
                (pending if m.group(2) else opens).update(m.group(1).split())
            elif m := LEAN_DECL.match(line):
                ns = [name for kind, name in scopes if kind == "namespace" and name]
                full = ".".join(ns + [m.group(2)]) if ns else f"{stem}.{m.group(2)}"
                cur = {"file": f, "line": i, "decl": m.group(1), "lines": [line], "ns": ns, "stem": stem,
                       "opens": opens | pending, "short": m.group(2)}
                pending = set()
                decls.setdefault(full, cur)
            else:
                pending = set()
    for d in decls.values():
        d["code"] = "\n".join(d.pop("lines")).strip()
    return decls


def lean_refs(decls: dict[str, dict]) -> dict[str, set]:
    """Each declaration's references to the others, matched by name: an identifier is tried as written, then under each
    enclosing namespace, each namespace opened before the declaration and the file's own name; a dotted identifier
    that matches nothing is tried by its first part (Settle.mk -> Settle). Local names that happen to equal a
    declaration's name over-match, which flags too much rather than too little."""
    top = {d["short"]: n for n, d in decls.items() if not d["ns"]}
    out = {}
    for n, d in decls.items():
        pre = [".".join(d["ns"][:k]) for k in range(len(d["ns"]), 0, -1)] + sorted(d["opens"]) + [d["stem"]]
        refs = set()
        for tok in set(LEAN_IDENT.findall(d["code"])):
            for t in ((tok, tok.split(".")[0]) if "." in tok else (tok,)):
                hit = t if t in decls else next((f"{p}.{t}" for p in pre if f"{p}.{t}" in decls), None) or top.get(t)
                if hit:
                    refs.add(hit)
                    break
        out[n] = refs - {n}
    return out


def lean_cite_id(name: str, decls: dict) -> str:
    """A Lean name as the spec cites it (UnbSeats.capture_bound) -> its declaration's full name."""
    if name in decls:
        return name
    ns, _, short = name.rpartition(".")
    f = LEAN_NS.get(ns)
    return next((n for n, d in decls.items() if d["file"] == f and d["short"] == short), name)


# ---- graph: the calculator --------------------------------------------------------------------------------------------
CALC_KEY = re.compile(r"^[a-z][a-z0-9_]*\.[a-z][a-z0-9_]*$")


@functools.lru_cache(maxsize=None)
def calc_questions() -> tuple[tuple, str]:
    """((id, module file, function name, metadata json), ...) for each question calc/registry.py registers, and an
    error message ('' if they loaded). Importing calc runs only its own modules (standard library only)."""
    sys.path.insert(0, str(REPO))
    try:
        from calc.questions import load_all
        Q = load_all()
    except Exception as ex:                                # noqa: BLE001: a broken calc must not break check
        return (), f"{type(ex).__name__}: {ex}"
    finally:
        sys.path.remove(str(REPO))
    out = []
    for q in Q.values():
        meta = {"id": q.id, "group": q.group, "title": q.title, "ask": q.ask, "params": list(q.params),
                "assumptions": list(q.assumptions), "metric": q.metric, "threshold": q.threshold,
                "knobs": [list(k) for k in q.knobs], "slow": q.slow, "source": q.source}
        f = "calc/" + q.fn.__module__.split(".", 1)[1].replace(".", "/") + ".py"
        out.append((q.id, f, q.fn.__name__, json.dumps(meta, sort_keys=True, ensure_ascii=False, default=str)))
    return tuple(out), ""


@functools.lru_cache(maxsize=None)
def py_module(path: str) -> tuple[dict, dict, set, str]:
    """A calc module, read with ast: (top-level name -> (source with decorators, names it reads, its string constants)),
    (imported name -> calc module file), every string constant, and the source."""
    import ast
    src = read(REPO / path)
    tree = ast.parse(src)
    lines = src.split("\n")
    pkg = pathlib.PurePosixPath(path).parent
    defs, imports = {}, {}

    def names(node):
        return {x.id for x in ast.walk(node) if isinstance(x, ast.Name)}

    def strs(node):
        return {x.value for x in ast.walk(node) if isinstance(x, ast.Constant) and isinstance(x.value, str)}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            start = min([d.lineno for d in node.decorator_list] + [node.lineno])
            defs[node.name] = ("\n".join(lines[start - 1:node.end_lineno]), names(node), strs(node))
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for t in targets:
                if isinstance(t, ast.Name):
                    defs[t.id] = (ast.get_source_segment(src, node) or "", names(node), strs(node))
        elif isinstance(node, ast.ImportFrom) and node.level:
            base = pkg
            for _ in range(node.level - 1):
                base = base.parent
            mod = base / (node.module or "").replace(".", "/") if node.module else base
            for a in node.names:
                as_mod = mod / f"{a.name}.py"
                target = str(as_mod) if (REPO / as_mod).exists() else str(mod) + ".py"
                if (REPO / target).exists():
                    imports[a.asname or a.name] = target
    strings = {x.value for x in ast.walk(tree) if isinstance(x, ast.Constant) and isinstance(x.value, str)}
    return defs, imports, strings, src


def question_code(path: str, fn: str) -> tuple[str, set, set]:
    """A question's code: its function (with the decorator) and the same-file names it reads, transitively; the calc
    modules those read; the string constants in them."""
    defs, imports, strings, src = py_module(path)
    if fn not in defs:                                     # not a plain top-level function: hash the whole file
        return src, set(imports.values()), strings
    seen, todo, mods = set(), [fn], set()
    while todo:
        n = todo.pop()
        if n in seen:
            continue
        seen.add(n)
        if n in defs:
            todo += sorted(defs[n][1])
        elif n in imports:
            mods.add(imports[n])
    used = sorted(n for n in seen if n in defs)
    return "\n\n".join(defs[n][0] for n in used), mods, set().union(*(defs[n][2] for n in used))


def calc_params_raw() -> dict:
    with open(CALC, "rb") as fh:
        raw = tomllib.load(fh)
    return {f"{sec}.{k}": e for sec, t in raw.items() for k, e in t.items()}


def graph_nodes(P: dict | None = None, spec: list[tuple[str, str]] | None = None,
                papers: list[tuple[str, str]] | None = None, notes: str | None = None,
                lean: dict[str, str] | None = None, calc: dict | None = None) -> dict:
    """Every node: id -> {kind, where, text, one set per edge kind, dangling}. Each input defaults to the repository's
    files (spec and papers as (name, text) pairs, notes as unb-spec.md's text, lean as {file: source}, calc as the flat
    calc/params.toml); tests pass edited copies."""
    P = load() if P is None else P
    spec = [(rel(f), read(f)) for f in spec_files()] if spec is None else spec
    papers = [(f, read(REPO / "papers" / f)) for f in paper_files()] if papers is None else papers
    notes = (read(NOTES) if NOTES.exists() else "") if notes is None else notes
    lean = lean_files() if lean is None else lean
    calc = calc_params_raw() if calc is None else calc
    nodes: dict[str, dict] = {}

    def add(n, kind, where, text, **extra):
        nodes[n] = {"kind": kind, "where": where, "text": text, **{k: set() for k in EDGE_KINDS}, **extra}
        return nodes[n]
    D = decision_nodes(notes)
    for k, (line, text) in D.items():
        add(k, "decision", f"notes/unb-spec.md:{line}", text)
    decls = lean_decls(lean)
    for n, refs in lean_refs(decls).items():
        d = decls[n]
        add(n, "lean", f"formal/{d['file']}:{d['line']}", d["code"], decl=d["decl"])["uses"] = refs
    for k, e in P.items():
        node = add(k, "param", f"protocol/params.toml [{k}]", json.dumps(e, sort_keys=True, ensure_ascii=False, default=str))
        node["decided"] = resolve_secs(sec_refs(str(e.get("src", "")), True), D)
    for ck, e in calc.items():
        node = add(f"calc:{ck}", "calc-param", f"calc/params.toml [{ck}]",
                   json.dumps(e, sort_keys=True, ensure_ascii=False, default=str), cls=e.get("cls", ""))
        node["decided"] = resolve_secs(sec_refs(str(e.get("src", "")), False), D)
    for k, e in P.items():
        for ln in e.get("lean", []):
            lid = lean_cite_id(ln, decls)
            (nodes[lid]["uses"] if lid in nodes else nodes[k]["uses"]).add(k if lid in nodes else lid)
        if e.get("calc"):
            c = f"calc:{e['calc']}"
            (nodes[c]["mirrors"] if c in nodes else nodes[k]["uses"]).add(k if c in nodes else c)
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

    def lean_ids(refs):
        return {lean_cite_id(d, decls) if LEAN_CITE.fullmatch(d) else d for d in refs}
    for n, kind, where, text in texts:
        if n in nodes:
            nodes[n].setdefault("duplicates", []).append(where)
            continue
        node = add(n, kind, where, text)
        node["uses"] = lean_ids(text_refs(P, ASSUMES.sub("", text), defined))
        node["assumes"] = lean_ids(assumes_refs(text, defined))
        if kind == "rule":
            node["decided"] = resolve_secs(sec_refs(text, False), D)
    questions, _ = calc_questions()
    modules: set[str] = set()

    def keys(strings):
        return {f"calc:{x}" for x in strings if x in calc} | {x for x in strings if x in P}
    for qid, path, fn, meta in questions:
        code, mods, strings = question_code(path, fn)
        m = json.loads(meta)
        node = add(f"calc:{qid}", "question", f"{path} ({fn})", meta + "\n" + code, qid=qid)
        node["uses"] = {f"calc:{x}" for x in m["params"]} | keys(strings) | mods
        cite = " ; ".join([m["source"], m["title"], m["ask"]] + m["assumptions"])
        node["cites"] = (rule_refs(cite, defined) | resolve_secs(sec_refs(cite, True), D)
                         | {lean_cite_id(f"{x.group(1)}.{x.group(2)}", decls) for x in LEAN_CITE.finditer(cite)})
        modules |= mods
    todo = sorted(modules)
    while todo:
        f = todo.pop()
        if f in nodes:
            continue
        _, imports, strings, src = py_module(f)
        add(f, "calc-module", f, src)["uses"] = (set(imports.values()) | keys(strings))
        todo += sorted(set(imports.values()))
    for n, e in nodes.items():
        e["dangling"] = sorted({d for k in EDGE_KINDS for d in e[k] if d not in nodes}, key=node_key)
        for k in EDGE_KINDS:
            e[k] = {d for d in e[k] if d in nodes and d != n}
    return nodes


def graph_sccs(nodes: dict) -> list[list[str]]:
    """Strongly connected components over both edge kinds (iterative Tarjan), each component after everything it
    relies on."""
    index, low, on, stack, out = {}, {}, set(), [], []
    deps = {n: sorted(set().union(*(e[k] for k in EDGE_KINDS)), key=node_key) for n, e in nodes.items()}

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
            out.append({"id": n, "kind": rec[n].get("kind", ""), "status": "removed", "because": []})
            continue
        if n not in rec:
            out.append({"id": n, "kind": nodes[n]["kind"], "status": "new", "because": []})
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
            out.append({"id": n, "kind": nodes[n]["kind"], "status": "changed", "because": because})
        elif because:
            out.append({"id": n, "kind": nodes[n]["kind"], "status": "stale", "because": because})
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
    todo = STALE_DO.get(s.get("kind", ""), "").format(q=s["id"].removeprefix("calc:"))
    for roots, (direct, via) in groups.items():
        more = f" and {len(via) - most} more" if len(via) > most else ""
        how = ", via " + ", ".join(via[:most]) + more if via else ""
        shown = ", ".join(roots[:most]) + (f" and {len(roots) - most} more" if len(roots) > most else "")
        parts.append(f"{shown} changed" + (", directly and" + how[1:] if direct and via else how))
    if s["status"] == "changed" and s.get("kind") == "param":
        todo = "a token number changes only on Lewis's written word; what derives from it is flagged, never recomputed"
    elif s["status"] != "stale":
        todo = ""
    return f"{s['id']}: " + "; ".join(parts) + (f"  [{todo}]" if todo else "")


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


def graph_closure(G: dict, down: bool) -> dict[str, int]:
    """Each node's transitive dependents (down=True) or dependencies, as a bitset over G['order'] (self excluded),
    computed once per component."""
    nodes, sccs = G["nodes"], G["sccs"]
    order = G.setdefault("order", sorted(nodes, key=node_key))
    bit = {n: 1 << i for i, n in enumerate(order)}
    comp = {m: i for i, c in enumerate(sccs) for m in c}
    members = [sum(bit[m] for m in c) for c in sccs]
    nxt: list[set] = [set() for _ in sccs]               # components one step away in the walk's direction
    for n, e in nodes.items():
        for k in EDGE_KINDS:
            for d in e[k]:
                a, b = comp[n], comp[d]
                if a != b:
                    (nxt[b] if down else nxt[a]).add(a if down else b)
    acc = [0] * len(sccs)
    for i in (reversed(range(len(sccs))) if down else range(len(sccs))):
        for j in nxt[i]:
            acc[i] |= members[j] | acc[j]
    return {n: (acc[comp[n]] | members[comp[n]]) & ~bit[n] for n in nodes}


def graph_summary(G: dict) -> dict:
    nodes = G["nodes"]
    kinds = {k: sum(e["kind"] == k for e in nodes.values()) for k in KINDS}
    edges = {k: sum(len(e[k]) for e in nodes.values()) for k in EDGE_KINDS}
    cited = {d for e in nodes.values() for k in EDGE_KINDS for d in e[k]}
    of = {k: sorted((n for n, e in nodes.items() if e["kind"] == k), key=node_key) for k in KINDS}
    deps = graph_closure(G, down=False)
    order = G["order"]
    params = sum(1 << i for i, n in enumerate(order) if nodes[n]["kind"] in ("param", "calc-param"))
    return {"kinds": kinds, "edges": edges,
            "cycles": sorted((c for c in G["sccs"] if len(c) > 1), key=lambda c: (-len(c), node_key(c[0]))),
            "dangling": sorted(((n, d) for n, e in nodes.items() for d in e["dangling"]), key=lambda x: node_key(x[0])),
            "uncited": [n for n in of["rule"] if n not in cited],
            "unfed": [n for n in of["question"] if not deps[n] & params],
            "unused_theorems": [n for n in of["lean"] if nodes[n]["decl"] in ("theorem", "lemma") and n not in cited],
            "unused_defs": [n for n in of["lean"] if nodes[n]["decl"] not in ("theorem", "lemma") and n not in cited],
            "unread_calc": [n for n in of["calc-param"] if n not in cited],
            "undeciding": [n for n in of["decision"] if n not in cited],
            "duplicates": sorted((n, e["duplicates"]) for n, e in nodes.items() if e.get("duplicates"))}


def graph_md(G: dict) -> str:
    """protocol/build/graph.md: a summary, then one section per node kind, each node with what it relies on and what
    relies on it."""
    nodes, S = G["nodes"], graph_summary(G)
    used_by: dict[str, set] = {n: set() for n in nodes}
    for n, e in nodes.items():
        for k in EDGE_KINDS:
            for d in e[k]:
                used_by[d].add(n)
    reach = {n: b.bit_count() for n, b in graph_closure(G, down=True).items()}

    def anchor(n):                                        # explicit: heading slugs collide (R1.11 and R11.1)
        return n.lower().replace(".", "-")

    def ref(n):
        return f"[{n}](#{anchor(n)})" if nodes.get(n, {}).get("kind") == "rule" else f"`{n}`"

    def refs(xs, most=None):
        xs = sorted(xs, key=node_key)
        more = f" and {len(xs) - most} more" if most and len(xs) > most else ""
        return ", ".join(ref(x) for x in xs[:most]) + more or "none"

    def edges(e, most=None):
        return "; ".join(f"{k}: {refs(e[k], most)}" for k in EDGE_KINDS if e[k]) or "none"

    def first(text, n=90):
        t = norm_text(text)
        return (t[:n] + "…" if len(t) > n else t).replace("|", "\\|")
    of = {k: sorted((n for n, e in nodes.items() if e["kind"] == k), key=node_key) for k in KINDS}
    lines = ["# Dependency graph", "",
             "Generated by `tools/protocol.py graph md` from protocol/spec, params.toml, notes/unb-spec.md, formal/, "
             "calc/ and papers/; do not edit. Each node lists what it relies on, by edge kind (uses, assumes, decided, "
             "mirrors, cites), and what relies on it. Reach: how many nodes depend on it, directly or not. "
             "`tools/protocol.py graph stale` lists what needs review, a proof run or a calc rerun after a change.", "",
             "Nodes: " + ", ".join(f"{v} {k}" for k, v in S["kinds"].items()) + ". Edges: "
             + ", ".join(f"{v} {k}" for k, v in S["edges"].items()) + ".", ""]
    for kind, title in (("rule", "rules"), ("param", "parameters")):
        top = sorted(of[kind], key=lambda n: (-reach[n], node_key(n)))[:15]
        lines += [f"## Most depended on: {title}", "", "| Node | Reach | Direct |", "|---|---|---|"]
        lines += [f"| {ref(n)} | {reach[n]} | {len(used_by[n])} |" for n in top] + [""]
    lines += ["## Cycles", "", "Nodes that rely on each other, hashed as one unit. A change to any member flags all of them.", ""]
    lines += [f"- {len(c)}: " + refs(c) for c in S["cycles"]] or ["none"]
    lines += ["", "## Dangling references", ""]
    lines += [f"- {ref(n)} cites `{d}`, which nothing defines" for n, d in S["dangling"]] or ["none"]
    lines += ["", f"## Rules nothing cites ({len(S['uncited'])})", "", refs(S["uncited"]), "",
              f"## Calc questions no parameter feeds ({len(S['unfed'])})", "", refs(S["unfed"]), "",
              f"## Lean theorems nothing uses ({len(S['unused_theorems'])})", "",
              "No rule, paper section, parameter, question or other declaration names them.", "",
              refs(S["unused_theorems"]), "",
              f"## Calc parameters nothing reads ({len(S['unread_calc'])})", "", refs(S["unread_calc"]), ""]
    lines += ["## Rules", ""]
    chapter = None
    for n in of["rule"]:
        e = nodes[n]
        f = e["where"].rpartition(":")[0]
        if f != chapter:
            chapter = f
            lines += [f"### {pathlib.Path(f).name}", ""]
        lines += [f'#### <a id="{anchor(n)}"></a>{n}', "", first(RULE_DEF.sub("", e["text"]), 160), ""]
        lines += [f"- {k.capitalize()}: {refs(e[k])}" for k in EDGE_KINDS if e[k] or k == "uses"]
        lines += [f"- Used by: {refs(used_by[n])}", f"- Reach: {reach[n]}", ""]
    tables = [("param", "Parameters", "| Parameter | Status | Relies on | Used by | Reach |",
               lambda n, e: f"| `{n}` | {json.loads(e['text']).get('status', '')} | {edges(e)} | {refs(used_by[n], 12)} | {reach[n]} |"),
              ("decision", "Decisions (notes/unb-spec.md)", "| Section | Heading | Relied on by | Reach |",
               lambda n, e: f"| `{n}` | {first(e['text'].split(chr(10))[0].lstrip('# '), 70)} | {refs(used_by[n], 12)} | {reach[n]} |"),
              ("lean", "Lean declarations", "| Name | Kind | Where | Uses | Used by | Reach |",
               lambda n, e: f"| `{n}` | {e['decl']} | {e['where']} | {refs(e['uses'], 8)} | {refs(used_by[n], 8)} | {reach[n]} |"),
              ("calc-param", "Calculator parameters", "| Parameter | Class | Relies on | Read by | Reach |",
               lambda n, e: f"| `{n}` | {e['cls']} | {edges(e)} | {refs(used_by[n], 8)} | {reach[n]} |"),
              ("question", "Calculator questions", "| Question | Where | Relies on | Reach |",
               lambda n, e: f"| `{n}` | {e['where']} | {edges(e, 10)} | {reach[n]} |"),
              ("calc-module", "Calculator modules", "| Module | Uses | Used by | Reach |",
               lambda n, e: f"| `{n}` | {refs(e['uses'], 10)} | {refs(used_by[n], 10)} | {reach[n]} |"),
              ("section", "Paper sections", "| Section | Relies on | Reach |",
               lambda n, e: f"| `{n}` | {edges(e, 12)} | {reach[n]} |")]
    for kind, title, head, row in tables:
        lines += [f"## {title}", "", head, "|" + "---|" * (head.count("|") - 1)]
        lines += [row(n, nodes[n]) for n in of[kind]] + [""]
    return "\n".join(lines)


def graph_check(strict: bool) -> tuple[list[str], list[str]]:
    """For `check`: (errors, warnings). Stale nodes warn unless strict; dangling references always warn."""
    G = graph()
    lock = lock_load()
    S = graph_summary(G)
    warns = [f"GRAPH dangling: {n} cites {d}, which nothing defines" for n, d in S["dangling"]]
    warns += [f"GRAPH duplicate: {n} is defined again at {', '.join(w)}" for n, w in S["duplicates"]]
    if calc_questions()[1]:
        warns.append(f"GRAPH calc questions not loaded, so not in the graph: {calc_questions()[1]}")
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
        for alias in (f"§{n}", f"calc:{n}"):              # 47.2 for §47.2, V1 or fees.fee_usd for calc:...
            if alias in G["nodes"]:
                args.node = alias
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
            e = G["nodes"][n]
            print(f"  {d:>2}  {n}  [{e['kind']}" + (f" {e['cls']}" if e.get("cls") else "") + ("" if k == "uses" else f", {k}") + "]")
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
