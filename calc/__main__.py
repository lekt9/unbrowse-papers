"""python3 -I calc ask Q5 | run --set k=v ... Q5 | all [--fast] | list | params | headline"""
import argparse
import json
import pathlib
import sys
import unittest

if __name__ == "__main__" and not __package__:    # `python3 -I calc` from the repo root: rerun as the calc package
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
    from calc.__main__ import main
    sys.exit(main())

from . import inputs, report, undecided
from .headline import headline
from .params import ParamError, load, parse_set
from .questions import load_all


def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="python3 -I calc", description="Unbrowse / UNB economy calculator")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("ask", help="answer one registered question with the defaults in params.toml")
    a.add_argument("id")
    r = sub.add_parser("run", help="answer one question with parameters changed")
    r.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    r.add_argument("id")
    al = sub.add_parser("all", help="re-run every question and write calc/REPORT.md and calc/INPUTS.md")
    al.add_argument("--fast", action="store_true", help="skip slow questions (E0, ~70 s)")
    al.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    al.add_argument("--no-sweep", action="store_true", help="skip the UNDECIDED pass (~2 min)")
    sub.add_parser("inputs", help="write calc/INPUTS.md (classes and ranges only; `all` adds which verdicts each flips)")
    u = sub.add_parser("undecided", help="UNDECIDED pass for some or all questions")
    u.add_argument("ids", nargs="*")
    u.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    sub.add_parser("check", help="run calc/tests; prints CALC_CHECK_PASSED on success")
    sub.add_parser("list", help="list question ids")
    sub.add_parser("params", help="list every parameter with its value and source")
    h = sub.add_parser("headline", help="print the numbers index.html shows, as JSON")
    h.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    return ap


def check() -> int:
    """Run calc/tests with unittest; 0 and CALC_CHECK_PASSED on success."""
    here = pathlib.Path(__file__).resolve().parent / "tests"
    sys.path.insert(0, str(here))
    res = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.discover(str(here), top_level_dir=str(here)))
    if not res.wasSuccessful():
        return 1
    print(f"CALC_CHECK_PASSED ({res.testsRun} tests, {len(res.skipped)} skipped)")
    return 0


def run_all(P, fast: bool, sweep: bool) -> str:
    """`calc all`: answer every question, run the UNDECIDED pass, write REPORT.md and INPUTS.md; returns the summary."""
    R, res = report.run_all(P, fast)
    und = undecided.run(P) if sweep else {}
    ipath = inputs.write(P, und or None)
    path = report.write_report(P, R, res, und, fast)
    bad, good, cur = report.counts(R, res)
    return (f"{len(res)} questions re-run ({cur} current, {len(res) - cur} historical); at defaults {bad} current break, "
            f"{good} hold, the rest depend. Report: {path}; inputs: {ipath}")


def dispatch(args) -> int:
    if args.cmd == "check":
        return check()
    P = load()
    if getattr(args, "set", None):
        P = parse_set(P, args.set)
    if args.cmd in ("ask", "run"):
        R = load_all()
        q = R.get(args.id.upper()) or R.get(args.id)
        if q is None:
            print(f"unknown question {args.id!r}; try: python3 -I calc list", file=sys.stderr)
            return 1
        print(report.block(q, q.fn(P), P))
    elif args.cmd == "all":
        print(run_all(P, args.fast, not args.no_sweep))
    elif args.cmd == "inputs":
        print(inputs.write(P))
    elif args.cmd == "undecided":
        info = undecided.run(P, qids=[i.upper() for i in args.ids] or None)
        for qid, d in info.items():
            key, how = undecided.first_settler(d, P)
            print(f"{qid:4} {d['status']:12} {undecided.explain(d, P)}" + (f" | settle first: {how} {key}" if key else ""))
    elif args.cmd == "list":
        for qid, q in load_all().items():
            print(f"{qid:5} {q.group:8} {'(historical) ' if q.retired else ''}{q.title}")
    elif args.cmd == "params":
        for k in P:
            why = P.meta[k].get("retired")
            print(f"{k} = {P[k]!r}  # {P.src[k]}" + (f"  [historical: retired by {why}]" if why else ""))
    elif args.cmd == "headline":
        print(json.dumps(headline(P), indent=1, default=str))
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI entry point; returns the exit status. Parameter errors print one line, not a traceback."""
    args = parser().parse_args(argv)
    try:
        return dispatch(args)
    except ParamError as e:
        print(f"calc: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
