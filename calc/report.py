"""Text for one question, and calc/REPORT.md for all of them."""
import datetime
import pathlib
import subprocess

from . import inputs, missed, undecided
from .registry import load_all

HERE = pathlib.Path(__file__).resolve().parent


def status_lines(d, P, md=False):
    """The UNDECIDED pass for one question: status, the unmeasured inputs it reads, what flips it, what settles it."""
    if d is None:
        return []
    deps = sorted(r["key"] for r in d["deps"])
    key, how = undecided.first_settler(d, P)
    L = [(f"**Status: {d['status']}.** " if md else f"Status: {d['status']}. ") + undecided.explain(d, P) + "."]
    L.append(("Unmeasured inputs it reads" + (f" ({d['swept']} swept)" if d["swept"] else "") + ": ")
             + (", ".join(f"`{k}`" for k in deps) if deps else "none") + ".")
    if key:
        L.append(f"Settle it first: {how} `{key}`.")
    return L


def block(q, r, P, md=False, d=None):
    """One question, its assumptions, metric, threshold, result and verdict."""
    h = "### " if md else ""
    L = [f"{h}{q.id}. {q.title}", "", f"**Question.** {q.ask}" if md else f"Question: {q.ask}", ""]
    if q.params or q.assumptions:
        L.append("**Assumptions.**" if md else "Assumptions:")
        for k in q.params:
            L.append(f"- `{k}` = {P[k]} ({P.src[k]})")
        for a in q.assumptions:
            L.append(f"- {a}")
        L.append("")
    L.append(f"**Metric.** {q.metric}. **Pass threshold:** {q.threshold}." if md else
             f"Metric: {q.metric}. Pass threshold: {q.threshold}.")
    L += ["", (f"**Result.** {r.answer}" if md else f"Answer: {r.answer}"), ""]
    if r.numbers:
        L.append("| number | value |\n|---|---|" if md else "Numbers:")
        for k, v in r.numbers:
            L.append(f"| {k} | {v} |" if md else f"  {k}: {v}")
        L.append("")
    if r.table:
        L += [r.table, ""]
    L.append(f"**Verdict at defaults: {r.verdict}.**" if md else f"Verdict at defaults: {r.verdict}")
    for s in status_lines(d, P, md):
        L += ["", s] if md else [s]
    if q.source:
        L.append(("Source: " + q.source))
    return "\n".join(L) + "\n"


def run_all(P, fast=False):
    R = load_all()
    results = {}
    for qid, q in R.items():
        if fast and q.slow:
            continue
        results[qid] = q.fn(P)
    return R, results


def write_report(P, fast=False, path=HERE / "REPORT.md", sweep=True):
    R, results = run_all(P, fast)
    und = undecided.run(P) if sweep else {}
    inputs.write(P, und or None, R)
    try:
        sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    except OSError:
        sha = "unknown"
    L = ["# Unbrowse economy calculator: report", "",
         f"Generated {datetime.date.today().isoformat()} from commit {sha} with `python3 -I calc all`"
         + (" --fast (slow questions skipped)" if fast else "") + ". Defaults are Whitepaper Draft 51 "
         "(calc/params.toml, each number tagged with its source). Ask one question: `python3 -I calc ask Q5`; "
         "change a number: `python3 -I calc run --set seats.seat_bond_usd=50 Q5`.", "",
         "## Verdicts", "",
         "Status comes from the UNDECIDED pass (calc/undecided.py): every input in params.toml marked UNMEASURED, and every "
         "MEASURED input with a spread, is swept across its stated range one at a time, then all together at their worst "
         "ends. FIRM = no swept input flips the verdict. UNDECIDED = some input flips it; the row names the one to settle "
         "first (measure = a fact about the world, decide = a design value nobody has set). Where every input is in "
         "calc/INPUTS.md. Holds/breaks in the status is the question's Metric against its threshold; for a 'depends' "
         "verdict that is the scenario the Metric line names (Q4: contributors reprice, so FIRM breaks). E*/S* "
         "reproductions are swept over params.toml inputs only; market_mc.py internals are not swept.", ""]
    if und:
        cnt = {}
        for d in und.values():
            k = "UNDECIDED" if d["status"] == "UNDECIDED" else d["status"]
            cnt[k] = cnt.get(k, 0) + 1
        L += [", ".join(f"{v} {k}" for k, v in sorted(cnt.items())) + f" of {len(und)} questions swept.", ""]
    L += ["| id | question | verdict at defaults | status | settle first |", "|---|---|---|---|---|"]
    for qid, r in results.items():
        d = und.get(qid)
        st, sf = ("not swept (slow)", "") if d is None else (d["status"], "")
        if d is not None:
            key, how = undecided.first_settler(d, P)
            sf = f"{how} `{key}`" if key else ""
        L.append(f"| {qid} | {R[qid].title} | {r.verdict} | {st} | {sf} |")
    L.append("")
    L.append(missed.render(R, P, results))
    groups = [("chat", "Lewis's questions, 26 Oct"), ("redteam", "Red team S1-S8, reproduced and re-run"),
              ("market", "Market Monte Carlo E1-E9, reproduced and re-run"), ("past", "Past assumptions and questions"),
              ("new", "New failure modes"), ("pos", "Proof-of-stake key-holder seats (pos_seats), Q8-Q14"),
              ("analysis", "Questions from the token-thesis analysis run, X1-X4"),
              ("flywheel", "Dynamic token flywheel vs pos_seats security, F1-F6"),
              ("ring", "The seat ring corrected: hypergeometric odds, shared holders, ERC-8004 grinding, R1")]
    for g, title in groups:
        L += [f"## {title}", ""]
        for qid, r in results.items():
            if R[qid].group == g:
                L.append(block(R[qid], r, P, md=True, d=und.get(qid)))
    path.write_text("\n".join(L))
    return path, R, results
