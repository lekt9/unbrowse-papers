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
    uv run tools/protocol.py build                protocol/build/spec.md and spec.html (needs `markdown`)

check fails on:
  - a placeholder that names no parameter, or a parameter the spec never uses;
  - a bare number in normative text (outside placeholders, code, section references, dates and rule ids);
  - a Lean name (in `lean`, or cited in the spec text) that formal/*.lean does not define;
  - a calc/params.toml default that disagrees with the parameter, unless the entry says why in `calc_note`
    (those are listed as known drift, not failures).
"""
import argparse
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
# a Lean name cited in prose, e.g. UnbSeats.capture_bound; built from LEAN_NS so a new namespace is checked too
LEAN_CITE = re.compile(r"\b(" + "|".join(sorted(LEAN_NS, key=len, reverse=True)) + r")\.(?!lean\b)([A-Za-z_][\w']*)")


class PlaceholderError(ValueError):
    """A {{key}} placeholder that names no parameter, or a format mode the parameter's unit does not allow."""


def read(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        return fh.read()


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
    src = read(os.path.join(FORMAL, f))
    return re.search(rf"^(?:private\s+)?(?:noncomputable\s+)?(?:theorem|def|lemma|abbrev|structure|inductive)\s+{re.escape(short)}\b",
                     src, re.M) is not None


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


def check_spec(P, files: list[str]) -> list[str]:
    """Spec files: placeholders resolve, no bare numbers, Lean citations exist, every parameter is named by a rule."""
    errs, used = [], set()
    if not files:
        errs.append("spec: protocol/spec/*.md not found")
    for f in files:
        text = read(f)
        try:
            fill(P, text, used)
        except PlaceholderError as ex:
            errs.append(f"spec: {os.path.relpath(f, REPO)}: {ex}")
        errs += lint(f, text)
        errs += check_lean_cites(os.path.relpath(f, REPO), text)
    unused = sorted(set(P) - used)
    if files and unused:
        errs.append("spec: parameters the rules never name (the generated table doesn't count): " + ", ".join(unused))
    return errs


def paper_files() -> list[str]:
    pdir = os.path.join(REPO, "papers")
    return sorted(f for f in os.listdir(pdir) if f.endswith(".md") and f != "README.md") if os.path.isdir(pdir) else []


def check_papers(P, papers: list[str]) -> list[str]:
    """Papers: every placeholder resolves and every Lean citation exists (papers may state measured and modelled
    numbers, so no bare-number lint)."""
    errs = []
    for f in papers:
        text = read(os.path.join(REPO, "papers", f))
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
                body = read(os.path.join(REPO, f))
            except (OSError, UnicodeDecodeError) as ex:
                notes.append(f"merge scan skipped {f}: {type(ex).__name__}")
                continue
            if re.search(r"^(<{7} |>{7} )", body, re.M):
                errs.append(f"merge: {f} holds unresolved conflict markers")
    return errs, notes


def check() -> int:
    """Run every check; print PROTOCOL_CHECK_PASSED or the problems and PROTOCOL_CHECK_FAILED."""
    P = load()
    files, papers = spec_files(), paper_files()
    calc_errs, notes = check_calc(P)
    merge_errs, skipped = check_merge_markers()
    errs = check_params(P) + check_sums(P) + calc_errs + check_spec(P, files) + check_papers(P, papers) + merge_errs
    for n in notes:
        print("KNOWN DRIFT " + n)
    for n in skipped:
        print("NOTE " + n)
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
    md = "\n\n".join(fill(P, read(f)) for f in spec_files())
    with open(os.path.join(BUILD, "spec.md"), "w") as fh:
        fh.write(md)
    body = markdown.markdown(md, extensions=["tables", "fenced_code", "toc", "attr_list"])
    title = re.search(r"^# (.+)$", md, re.M)
    title = html.escape(title.group(1)) if title else "Unbrowse protocol"
    css_path = os.path.join(REPO, "protocol", "spec.css")
    css = read(css_path) if os.path.exists(css_path) else ""
    with open(os.path.join(BUILD, "spec.html"), "w") as fh:
        fh.write(f"<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><title>{title}</title>"
                 f"<link href=\"https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,300..700;1,8..60,300..700&family=JetBrains+Mono:wght@400;500&display=swap\" rel=\"stylesheet\">"
                 f"<style>{css}</style></head><body><main>{body}</main></body></html>\n")
    print(f"built protocol/build/spec.md, spec.html ({len(md.split())} words)")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tools/protocol.py", description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="spec checks; prints PROTOCOL_CHECK_PASSED")
    sub.add_parser("build", help="protocol/build/spec.md and spec.html (needs `markdown`)")
    f = sub.add_parser("fill", help="fill placeholders in any text file")
    f.add_argument("src")
    f.add_argument("out")
    args = ap.parse_args(argv)
    if args.cmd == "check":
        return check()
    if args.cmd == "build":
        return build()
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
