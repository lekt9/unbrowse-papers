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
    from .registry import HISTORY
    L = [f"{h}{q.id}. {q.title}", ""]
    if q.id in HISTORY:
        L += [f"**History.** {HISTORY[q.id]}." if md else f"History: {HISTORY[q.id]}.", ""]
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
         "> **Historical in part.** The models run on Draft 57 defaults and predate spec §70–§72: their verdicts on "
         "seats, the refund right and the deposit describe retired rules, and S4 describes the Draft 50 bounty and "
         "match that spec §80 retired. D1 checks the bounties of spec §80 (adopted 2 Nov 2026).", "",
         f"Generated {datetime.date.today().isoformat()} from commit {sha} with `python3 -I calc all`"
         + (" --fast (slow questions skipped)" if fast else "") + ". Defaults are Whitepaper Draft 57 "
         "(calc/params.toml, each number tagged with its source). Ask one question: `python3 -I calc ask Q5`; "
         "change a number: `python3 -I calc run --set seats.seat_bond_usd=50 Q5`.", "",
         "## Verdicts", "",
         "Status comes from the UNDECIDED pass (calc/undecided.py): every input in params.toml marked UNMEASURED, and every "
         "MEASURED input with a spread, is swept across its stated range one at a time, then all together at their worst "
         "ends. FIRM = no swept input flips the verdict. UNDECIDED = some input flips it; the row names the one to settle "
         "first (measure = a fact about the world, decide = a design value nobody has set). Where every input is in "
         "calc/INPUTS.md. Holds/breaks in the status is the question's Metric against its threshold; for a 'depends' "
         "verdict that is the scenario the Metric line names (Q4: contributors reprice, so FIRM breaks). E*/S* "
         "reproductions are swept over params.toml inputs only; market_mc.py internals are not swept.", "",
         "Map size is a function of time (Lewis, 26 Oct 2026): sites(t) grows from today's 512 registry hosts (month 0 "
         "only; the API's 641-643 counts tools) toward the indexable web (`map.ceiling_sites`, Netcraft active sites July "
         "2026, swept from Common Crawl's 33.9M registered domains to Netcraft's 1.49B hostnames) by the two-sided growth "
         "model fitted to prod telemetry (G1: published sites draw agents, agents' learns and paid calls add routes, "
         "routes break), or along the old logistic curve (M1). Every map-dependent question reports months 0, 6, 12, 24, "
         "36, 48, 60 and the ceiling. The per-seat fee (`seats.fee_rule` = least, a proposal) is in R2, G2 and F1-F6. "
         "Map value = R(t) x measured rebuild cost per route, shown in both regimes: scripted engine $0.00017 "
         "(Fargate; $0.0010 at Browserbase's price) and model-driven $0.126 (sim/rebuild-2026-10-26 in the proof run, "
         "spec §39). The S1-S8 and E1-E9 reproductions keep the red team's fixed 2,000 routes by design so they stay "
         "byte-identical to the archived runs; the re-run questions use R(t).", ""]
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
    groups = [("economy", "The current economy (spec §68 to §91): line flow, pool yield, UNB demand, the burn cap, dormant stake, wash use, company revenue, unlocks, loops and bounties, V1-V10; bidding for stake (proposed), V11-V13 (calc/ECONOMY.md)"), ("map", "Map size over time: sites(t) toward the indexable web, M1"), ("growth", "Two-sided growth fitted to prod telemetry (G1) and the per-seat fee as the map grows (G2)"), ("chat", "Lewis's questions, 26 Oct"), ("redteam", "Red team S1-S8, reproduced and re-run"),
              ("market", "Market Monte Carlo E1-E9, reproduced and re-run"), ("past", "Past assumptions and questions"),
              ("new", "New failure modes"), ("pos", "Proof-of-stake key-holder seats (pos_seats), Q8-Q14"),
              ("analysis", "Questions from the token-thesis analysis run, X1-X4"),
              ("flywheel", "Dynamic token flywheel vs pos_seats security, F1-F6"),
              ("ring", "The seat ring corrected: hypergeometric odds, shared holders, ERC-8004 grinding (R1); ring seats as the map grows (R2)"),
              ("proposals", "Proposals of 27 Oct 2026 on Draft 58: holders paid on working routes (H1, H2); capacity tied to the bond's dollar value (B1)")]
    for g, title in groups:
        L += [f"## {title}", ""]
        for qid, r in results.items():
            if R[qid].group == g:
                L.append(block(R[qid], r, P, md=True, d=und.get(qid)))
    path.write_text("\n".join(L))
    return path, R, results
