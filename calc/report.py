"""Text for one question, and calc/REPORT.md for all of them."""
import datetime
import pathlib
import subprocess

from . import missed, undecided
from .params import CALC_DIR, Params, write_atomic
from .questions import load_all
from .registry import Question, Result



def status_lines(d: dict | None, P: Params, md: bool = False) -> list[str]:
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


def block(q: Question, r: Result, P: Params, md: bool = False, d: dict | None = None) -> str:
    """One question, its assumptions, metric, threshold, result and verdict."""
    h = "### " if md else ""
    L = [f"{h}{q.id}. {q.title}", ""]
    if q.retired:
        L += [(f"**Historical.** " if md else "Historical: ") + f"retired by {q.retired}. Runs at the values it was built "
              "on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.", ""]
    L += [f"**Question.** {q.ask}" if md else f"Question: {q.ask}", ""]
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


GROUP_TITLES = (
    ("map", "Map size over time: sites(t) toward the indexable web, M1"),
    ("growth", "Two-sided growth fitted to prod telemetry (G1) and the per-seat fee as the map grows (G2)"),
    ("chat", "Lewis's questions, 26 Oct"),
    ("redteam", "Red team S1-S8, reproduced and re-run"),
    ("market", "Market Monte Carlo E1-E9, reproduced and re-run"),
    ("past", "Past assumptions and questions"),
    ("new", "New failure modes"),
    ("pos", "Proof-of-stake key-holder seats (pos_seats), Q8-Q14"),
    ("analysis", "Questions from the token-thesis analysis run, X1-X4"),
    ("flywheel", "Dynamic token flywheel vs pos_seats security, F1-F6"),
    ("ring", "The seat ring corrected: hypergeometric odds, shared holders, ERC-8004 grinding (R1); ring seats as the map "
             "grows (R2)"),
    ("proposals", "Proposals of 27 Oct 2026 on Draft 58: holders paid on working routes (H1, H2); capacity tied to the "
                  "bond's dollar value (B1)"),
)
# Heading for a group's current questions where GROUP_TITLES describes its historical ones.
CURRENT_TITLES = {
    "growth": "Two-sided growth fitted to prod telemetry (G1)",
    "chat": "Cold start under the current rules (Q6)",
    "redteam": "Bounties as stakes, spec §80, §84, §88, §90 (D1)",
    "past": "Past questions re-run under the current rules",
    "proposals": "The serving node's 5%, spec §47.2 and R4.3 (H2)",
}
HEADER = CALC_DIR / "report_header.md"     # the report's fixed prose; <<date>>, <<sha>> and <<fast>> are filled in


def run_all(P: Params, fast: bool = False) -> tuple[dict[str, Question], dict[str, Result]]:
    """Every question answered at P (slow ones skipped when `fast`)."""
    R = load_all()
    results = {qid: q.fn(P) for qid, q in R.items() if not (fast and q.slow)}
    return R, results


def git_sha() -> str:
    """Short hash of the checked-out commit, or "unknown" outside a git checkout."""
    try:
        r = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=CALC_DIR, capture_output=True, text=True,
                           timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return "unknown"
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else "unknown"


def header(fast: bool) -> list[str]:
    """The report's opening lines: report_header.md with today's date, the commit and the --fast note filled in."""
    text = (HEADER.read_text().replace("<<date>>", datetime.date.today().isoformat()).replace("<<sha>>", git_sha())
            .replace("<<fast>>", " --fast (slow questions skipped)" if fast else ""))
    return text.split("\n")


def status_counts(und: dict) -> str:
    """'12 FIRM holds, ... of N questions swept.' for the verdicts section."""
    cnt = {}
    for d in und.values():
        cnt[d["status"]] = cnt.get(d["status"], 0) + 1
    return ", ".join(f"{v} {k}" for k, v in sorted(cnt.items())) + f" of {len(und)} questions swept."


def verdict_rows(R: dict, results: dict, und: dict, P: Params) -> list[str]:
    """The verdicts table for the current questions: one row per question with its status and the input to settle
    first."""
    L = ["| id | question | verdict at defaults | status | settle first |", "|---|---|---|---|---|"]
    for qid, r in results.items():
        if R[qid].retired:
            continue
        d = und.get(qid)
        st, sf = ("not swept (slow)", "") if d is None else (d["status"], "")
        if d is not None:
            key, how = undecided.first_settler(d, P)
            sf = f"{how} `{key}`" if key else ""
        L.append(f"| {qid} | {R[qid].title} | {r.verdict} | {st} | {sf} |")
    return L


def historical_rows(R: dict, results: dict) -> list[str]:
    """The historical questions: their verdict at the values they were built on, and the rule that retired them."""
    L = ["| id | question | verdict (historical values) | retired by |", "|---|---|---|---|"]
    for qid, r in results.items():
        if R[qid].retired:
            L.append(f"| {qid} | {R[qid].title} | {r.verdict} | {R[qid].retired} |")
    return L


def counts(R: dict, results: dict) -> tuple[int, int, int]:
    """(breaks, holds, total) at defaults over the current questions only."""
    cur = [r for qid, r in results.items() if not R[qid].retired]
    return (sum(1 for x in cur if x.verdict.startswith("breaks")), sum(1 for x in cur if x.verdict == "holds"), len(cur))


def render(P: Params, R: dict, results: dict, und: dict, fast: bool = False) -> str:
    """REPORT.md: header, verdicts table, the missed-anything pass, then every question by group."""
    L = header(fast)
    if und:
        L += [status_counts(und), ""]
    L += verdict_rows(R, results, und, P)
    b, h, n = counts(R, results)
    L += ["", f"At defaults, {b} of {n} current questions break and {h} hold; the rest depend.", "",
          "## Historical questions", "",
          "These model rules the spec has retired. They run at the values they were built on (calc/historical.toml, "
          "calc/retired.py) and are kept as the record of why each rule went; they are not swept and not counted above.",
          ""]
    L += historical_rows(R, results)
    L.append("")
    L.append(missed.render(R, P, results))
    for g, title in GROUP_TITLES:
        cur = [qid for qid in results if R[qid].group == g and not R[qid].retired]
        old = [qid for qid in results if R[qid].group == g and R[qid].retired]
        for qids, t in ((cur, CURRENT_TITLES.get(g, title)), (old, title + " (historical)")):
            if not qids:
                continue
            L += [f"## {t}", ""]
            for qid in qids:
                L.append(block(R[qid], results[qid], P, md=True, d=und.get(qid)))
    return "\n".join(L)


def write_report(P: Params, R: dict, results: dict, und: dict, fast: bool = False,
                 path: pathlib.Path = CALC_DIR / "REPORT.md") -> pathlib.Path:
    """Write REPORT.md only; calc/__main__.py writes INPUTS.md with inputs.write from the same UNDECIDED pass."""
    write_atomic(path, render(P, R, results, und, fast))
    return path
