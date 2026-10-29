"""python3 -I calc ask Q5 | run --set k=v ... Q5 | all [--fast] | list | params | headline"""
import argparse
import json
import pathlib
import sys

if __package__ in (None, ""):          # allow `python -I calc` from the repo root
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
    __package__ = "calc"

from .params import load, parse_set          # noqa: E402
from .registry import load_all               # noqa: E402
from . import report                         # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -I -m calc", description="Unbrowse / UNB economy calculator")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("ask", help="answer one registered question with Draft 51 defaults")
    a.add_argument("id")
    r = sub.add_parser("run", help="answer one question with parameters changed")
    r.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    r.add_argument("id")
    al = sub.add_parser("all", help="re-run every question and write calc/REPORT.md")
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
    args = ap.parse_args(argv)

    if args.cmd == "check":
        import unittest
        here = pathlib.Path(__file__).resolve().parent / "tests"
        sys.path.insert(0, str(here))
        res = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.discover(str(here), top_level_dir=str(here)))
        if res.wasSuccessful():
            print(f"CALC_CHECK_PASSED ({res.testsRun} tests, {len(res.skipped)} skipped)")
            return
        sys.exit(1)
    P = load()
    R = load_all()
    if args.cmd in ("ask", "run"):
        if args.cmd == "run":
            P = parse_set(P, args.set)
        q = R.get(args.id.upper()) or R.get(args.id)
        if q is None:
            sys.exit(f"unknown question {args.id!r}; try: python3 -I calc list")
        print(report.block(q, q.fn(P), P))
    elif args.cmd == "all":
        P = parse_set(P, args.set)
        path, R, res = report.write_report(P, fast=args.fast, sweep=not args.no_sweep)
        bad = sum(1 for x in res.values() if x.verdict.startswith("breaks"))
        print(f"{len(res)} questions re-run; at defaults {bad} break, "
              f"{sum(1 for x in res.values() if x.verdict == 'holds')} hold, the rest depend. Report: {path}; inputs: "
              f"{path.with_name('INPUTS.md')}")
    elif args.cmd == "inputs":
        from . import inputs
        print(inputs.write(P))
    elif args.cmd == "undecided":
        from . import undecided
        P = parse_set(P, args.set)
        info = undecided.run(P, qids=[i.upper() for i in args.ids] or None)
        for qid, d in info.items():
            key, how = undecided.first_settler(d, P)
            print(f"{qid:4} {d['status']:12} {undecided.explain(d, P)}" + (f" | settle first: {how} {key}" if key else ""))
    elif args.cmd == "list":
        for qid, q in R.items():
            print(f"{qid:5} {q.group:8} {q.title}")
    elif args.cmd == "params":
        for k in P:
            print(f"{k} = {P[k]!r}  # {P.src[k]}")
    elif args.cmd == "headline":
        from .headline import headline
        print(json.dumps(headline(parse_set(P, args.set)), indent=1, default=str))


if __name__ == "__main__":
    main()
