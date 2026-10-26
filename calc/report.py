"""Text for one question, and calc/REPORT.md for all of them."""
import datetime
import pathlib
import subprocess

from . import missed
from .registry import load_all

HERE = pathlib.Path(__file__).resolve().parent


def block(q, r, P, md=False):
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
    L.append(f"**Verdict: {r.verdict}.**" if md else f"Verdict: {r.verdict}")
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


def write_report(P, fast=False, path=HERE / "REPORT.md"):
    R, results = run_all(P, fast)
    try:
        sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    except OSError:
        sha = "unknown"
    L = ["# Unbrowse economy calculator: report", "",
         f"Generated {datetime.date.today().isoformat()} from commit {sha} with `python3 -I calc all`"
         + (" --fast (slow questions skipped)" if fast else "") + ". Defaults are Whitepaper Draft 51 "
         "(calc/params.toml, each number tagged with its source). Ask one question: `python3 -I calc ask Q5`; "
         "change a number: `python3 -I calc run --set seats.seat_bond_usd=50 Q5`.", "",
         "## Verdicts", "", "| id | question | verdict |", "|---|---|---|"]
    for qid, r in results.items():
        L.append(f"| {qid} | {R[qid].title} | {r.verdict} |")
    L.append("")
    L.append(missed.render(R, P, results))
    groups = [("chat", "Lewis's questions, 26 Oct"), ("redteam", "Red team S1-S8, reproduced and re-run"),
              ("market", "Market Monte Carlo E1-E9, reproduced and re-run"), ("past", "Past assumptions and questions"),
              ("new", "New failure modes"), ("pos", "Proof-of-stake key-holder seats (pos_seats), Q8-Q14"),
              ("analysis", "Questions from the token-thesis analysis run, X1-X4"),
              ("flywheel", "Dynamic token flywheel vs pos_seats security, F1-F6")]
    for g, title in groups:
        L += [f"## {title}", ""]
        for qid, r in results.items():
            if R[qid].group == g:
                L.append(block(R[qid], r, P, md=True))
    path.write_text("\n".join(L))
    return path, R, results
