# /// script
# requires-python = ">=3.11"
# dependencies = ["markdown>=3.5"]
# ///
"""Build and check the protocol spec from one parameter file.

protocol/params.toml holds every protocol number once. Documents name a parameter as {{key}} (value and unit),
{{key:n}} (bare number), {{key:pct}} (a share as a percentage) or {{key:status}}. Two generated blocks:
{{params-table}} (every parameter, its status and source) and {{lean-table}} (parameters and the Lean names that use
them).

    python3 -I tools/protocol.py check            spec checks (no dependencies; Python 3.11+ for tomllib)
    python3 -I tools/protocol.py fill IN OUT      fill placeholders in any text file
    uv run tools/protocol.py build                protocol/build/spec.md and spec.html (needs `markdown`)

check fails on:
  - a placeholder that names no parameter, or a parameter the spec never uses;
  - a bare number in normative text (outside placeholders, code, section references, dates and rule ids);
  - a Lean name (in `lean`, or cited in the spec text) that formal/*.lean does not define;
  - a calc/params.toml default that disagrees with the parameter, unless the entry says why in `calc_note`
    (those are listed as known drift, not failures).
"""
from __future__ import annotations

import html
import os
import re
import sys
import tomllib

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARAMS = os.path.join(REPO, "protocol", "params.toml")
SPEC_DIR = os.path.join(REPO, "protocol", "spec")
BUILD = os.path.join(REPO, "protocol", "build")
CALC = os.path.join(REPO, "calc", "params.toml")
FORMAL = os.path.join(REPO, "formal")
LEAN_NS = {"Unb": "UnbEconomy.lean", "UnbLaunch": "UnbLaunch.lean", "UnbSeats": "UnbSeats.lean",
           "UnbDesign": "UnbDesign.lean", "UnbShare": "UnbShare.lean", "UnbContest": "UnbContest.lean",
           "UnbPool": "UnbPool.lean", "UnbVerify": "UnbVerify.lean"}
STATUSES = {"constant", "launch", "proposed", "open", "client"}
UNITS = {"UNB", "USDC", "share", "count", "epochs", "months", "hours", "minutes", "blocks", "bps", "ratio", "text"}
PH = re.compile(r"\{\{\s*([a-z0-9_.-]+)(?::([a-z]+))?\s*\}\}")


def load():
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
            raise ValueError(f"{key}: pct on unit {u}")
        return pct(v)
    if mode == "status":
        return e["status"]
    if mode not in (None, ""):
        raise ValueError(f"{key}: unknown mode {mode}")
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
    text = (text.replace("{{params-table}}", params_table(P)).replace("{{lean-table}}", lean_table(P))
            .replace("{{open-table}}", open_table(P)))

    def sub(m):
        key, mode = m.group(1), m.group(2)
        if key not in P:
            raise KeyError(key)
        if used is not None:
            used.add(key)
        return fmt(P, key, mode)
    return PH.sub(sub, text)


def spec_files():
    if not os.path.isdir(SPEC_DIR):
        return []
    return [os.path.join(SPEC_DIR, f) for f in sorted(os.listdir(SPEC_DIR)) if f.endswith(".md")]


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
            bad.append(f"{os.path.relpath(path, REPO)}:{i}: bare number '{m.group(0)}' (use a {{{{param}}}}, or code for a formula)")
    return bad


# ---- Lean and calc cross-checks -------------------------------------------------------------------------------------
def lean_defined(name):
    ns, _, short = name.rpartition(".")
    f = LEAN_NS.get(ns)
    if not f:
        return False
    src = open(os.path.join(FORMAL, f)).read()
    return re.search(rf"^(?:private\s+)?(?:noncomputable\s+)?(?:theorem|def|lemma|abbrev|structure|inductive)\s+{re.escape(short)}\b",
                     src, re.M) is not None


def calc_value(calc, key):
    sec, _, k = key.partition(".")
    return calc.get(sec, {}).get(k, {}).get("v")


def same(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return abs(a - b) <= 1e-9 * max(1.0, abs(a))
    return a == b


def check():
    errs, notes = [], []
    P = load()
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
    # sums that the rules require
    s = sum(P[f"fees.{x}"]["v"] for x in ("contributor", "website", "server", "burn", "platform"))
    if not same(s, 1.0):
        errs.append(f"params: detail-fee split sums to {s}")
    s = sum(P[f"fees.{x}"]["v"] for x in ("skill_author", "skill_burn", "skill_platform"))
    if not same(s, 1.0):
        errs.append(f"params: skill split sums to {s}")
    s = sum(P[f"bounty.{x}"]["v"] for x in ("builder", "burn", "platform"))
    if not same(s, 1.0):
        errs.append(f"params: bounty split sums to {s}")
    s = sum(P[f"allocation.{x}"]["v"] for x in ("reserve", "treasury_1", "treasury_2", "team", "public_pool", "airdrop"))
    if not same(s, 1.0):
        errs.append(f"params: allocation sums to {s}")
    if P["allocation.airdrop"]["v"] != 0:
        errs.append("params: allocation.airdrop must be 0 (spec §68.2 item 4)")
    if not (P["vesting.lock_short"]["v"] < P["vesting.lock_long"]["v"]):
        errs.append("params: vesting.lock_short must be shorter than vesting.lock_long")
    # spec §80: launch sponsorship and commitment release stay wash-proof (Unb.sponsored_wash_bound,
    # Unb.sponsor_le_site, Unb.commit_release_loses)
    v = lambda k: P[k]["v"]
    sponsor = v("bounty.sponsor_builder") + v("bounty.sponsor_payer")
    kept = v("fees.contributor") + v("fees.server")
    if not kept + sponsor < 1.0:
        errs.append("params: sponsored self-payment recovers the whole call (sponsored_wash_bound)")
    if sponsor > v("fees.website") + 1e-12:
        errs.append("params: sponsorship above the site share, so an escrow claim can't net it out (sponsor_le_site)")
    # a commitment is in UNB and paid out with no swap (owner, 2 Nov 2026): the builder and platform take their shares of it whole
    gain = v("bounty.builder") + v("bounty.platform")
    if not (1 - kept) * v("bounty.release_multiple") > gain:
        errs.append("params: unsponsored fake volume can release a commitment at a profit (commit_release_loses)")
    if not (1 - kept - sponsor) * v("bounty.release_multiple") / v("bounty.sponsored_weight") > gain:
        errs.append("params: sponsored fake volume can release a commitment at a profit (commit_release_loses)")
    # calc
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
    # spec
    used = set()
    files = spec_files()
    if not files:
        errs.append("spec: protocol/spec/*.md not found")
    for f in files:
        text = open(f).read()
        try:
            fill(P, text, used)
        except KeyError as ex:
            errs.append(f"spec: {os.path.relpath(f, REPO)} names unknown parameter {ex}")
        except ValueError as ex:
            errs.append(f"spec: {os.path.relpath(f, REPO)}: {ex}")
        errs += lint(f, text)
        for m in re.finditer(r"\b(Unb|UnbLaunch|UnbSeats|UnbDesign|UnbShare|UnbPool|UnbVerify)\.(?!lean\b)([A-Za-z_][\w']*)", text):
            n = f"{m.group(1)}.{m.group(2)}"
            if not lean_defined(n):
                errs.append(f"lean: {os.path.relpath(f, REPO)} cites {n}, not defined in formal/")
    # papers: every placeholder resolves (papers may state measured and modelled numbers, so no bare-number lint)
    pdir = os.path.join(REPO, "papers")
    papers = sorted(f for f in os.listdir(pdir) if f.endswith(".md") and f != "README.md") if os.path.isdir(pdir) else []
    for f in papers:
        try:
            fill(P, open(os.path.join(pdir, f)).read())
        except KeyError as ex:
            errs.append(f"papers: {f} names unknown parameter {ex}")
        except ValueError as ex:
            errs.append(f"papers: {f}: {ex}")
        for m in re.finditer(r"\b(Unb|UnbLaunch|UnbSeats|UnbDesign|UnbShare|UnbPool|UnbVerify)\.(?!lean\b)([A-Za-z_][\w']*)", open(os.path.join(pdir, f)).read()):
            if not lean_defined(f"{m.group(1)}.{m.group(2)}"):
                errs.append(f"lean: papers/{f} cites {m.group(1)}.{m.group(2)}, not defined in formal/")
    unused = sorted(set(P) - used)
    if files and unused:
        errs.append("spec: parameters the rules never name (the generated table doesn't count): " + ", ".join(unused))
    for n in notes:
        print("KNOWN DRIFT " + n)
    if errs:
        print(f"\n{len(errs)} problems:")
        for e in errs:
            print("  " + e)
        print("PROTOCOL_CHECK_FAILED")
        return 1
    print(f"PROTOCOL_CHECK_PASSED: {len(P)} parameters, {len(files)} spec files, {len(papers)} papers, {len(notes)} known calc differences")
    return 0


def build():
    import markdown  # lazy: check needs no dependencies
    P = load()
    os.makedirs(BUILD, exist_ok=True)
    md = "\n\n".join(fill(P, open(f).read()) for f in spec_files())
    with open(os.path.join(BUILD, "spec.md"), "w") as fh:
        fh.write(md)
    body = markdown.markdown(md, extensions=["tables", "fenced_code", "toc", "attr_list"])
    title = re.search(r"^# (.+)$", md, re.M)
    title = html.escape(title.group(1)) if title else "Unbrowse protocol"
    css = open(os.path.join(REPO, "protocol", "spec.css")).read() if os.path.exists(
        os.path.join(REPO, "protocol", "spec.css")) else ""
    with open(os.path.join(BUILD, "spec.html"), "w") as fh:
        fh.write(f"<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><title>{title}</title>"
                 f"<link href=\"https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,300..700;1,8..60,300..700&family=JetBrains+Mono:wght@400;500&display=swap\" rel=\"stylesheet\">"
                 f"<style>{css}</style></head><body><main>{body}</main></body></html>\n")
    print(f"built protocol/build/spec.md, spec.html ({len(md.split())} words)")
    return 0


def main(argv):
    if len(argv) >= 2 and argv[1] == "check":
        return check()
    if len(argv) >= 2 and argv[1] == "build":
        return build()
    if len(argv) == 4 and argv[1] == "fill":
        P = load()
        with open(argv[3], "w") as fh:
            fh.write(fill(P, open(argv[2]).read()))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
