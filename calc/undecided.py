"""The UNDECIDED pass (Lewis 26 Oct: no guessed numbers). For every question, sweep each input nobody has measured or
decided (cls UNMEASURED in params.toml), and each MEASURED input with a spread, across its stated range one at a time,
then all of them together at their worst ends. A question whose verdict flips anywhere in a range is UNDECIDED, with
the input, the value where it flips and what would settle it (a measurement or a decision). A question no swept input
can flip is FIRM.

The verdict is read from the question's margin (> 0 holds) when it has one, else from the first word of its verdict
(holds / breaks / depends) and its metric. Dependence is found by moving each input to its two ends; an input that
moves nothing at either end is taken as not read (a non-monotone dependence inside the range would be missed)."""
import math
import multiprocessing as mp
import os
from concurrent.futures import ProcessPoolExecutor

from .fmt import short
from .params import Params, load, sweepable
from .questions import load_all
from .registry import DOMAIN_ERRORS, Question, margin_at

GRID = 7          # points across a dependent input's range
SLOW_S = 0.5      # a question without a margin slower than this is swept over its declared params only


def _grid(lo: float, hi: float, as_int: bool) -> list[float]:
    if lo > 0 and hi / lo >= 20:
        pts = [lo * (hi / lo) ** (i / (GRID - 1)) for i in range(GRID)]
    else:
        pts = [lo + (hi - lo) * i / (GRID - 1) for i in range(GRID)]
    return sorted(set(int(round(p)) for p in pts)) if as_int else pts


def _points(P: Params, key: str, spec: list) -> list:
    d = P[key]
    if isinstance(d, (bool, str)):
        return spec[1:]
    lo, hi = spec[1], spec[2]
    as_int = isinstance(d, int) and not isinstance(d, bool) and float(lo).is_integer() and float(hi).is_integer()
    return _grid(lo, hi, as_int)


def evaluate(q: Question, P: Params) -> tuple | None:
    """('margin', value) or ('verdict', first word, metric, verdict text); None if the question fails at P."""
    if q.margin:
        v = margin_at(q, P)
        return None if v is None else ("margin", v)
    try:
        r = q.fn(P)
    except DOMAIN_ERRORS:      # an input outside what a model handles is reported as ERROR; a bug propagates
        return None
    return ("verdict", r.verdict.split()[0], r.metric, r.verdict)


def side(e: tuple | None) -> str | None:
    if e is None:
        return None
    if e[0] == "margin":
        return "holds" if e[1] > 0 else "breaks"
    return e[1]


def _same(a: tuple | None, b: tuple | None) -> bool:
    if a is None or b is None:
        return a is b
    if a[0] != b[0]:
        return False
    if a[0] == "margin":
        return math.isclose(a[1], b[1], rel_tol=1e-9, abs_tol=1e-12) or (math.isinf(a[1]) and a[1] == b[1])
    m1, m2 = a[2], b[2]
    same_m = (m1 == m2) or (isinstance(m1, float) and isinstance(m2, float)
                            and (math.isclose(m1, m2, rel_tol=1e-9, abs_tol=1e-12) or (math.isnan(m1) and math.isnan(m2))))
    return a[1] == b[1] and same_m and a[3] == b[3]


def _flip_point(q: Question, P: Params, key: str, a: float, b: float, sa: str) -> float | tuple:
    """Bisect between grid points a (side sa) and b (other side) for a numeric input with a margin."""
    if not q.margin or isinstance(P[key], (bool, str)):
        return (a, b)
    as_int = isinstance(P[key], int) and not isinstance(P[key], bool)
    for _ in range(30):
        mid = (a + b) / 2
        if as_int:
            mid = int(round(mid))
            if mid in (a, b):
                break
        s = side(evaluate(q, P.with_({key: mid})))
        if s is None:
            break
        if s == sa:
            a = mid
        else:
            b = mid
    return b if as_int else (a + b) / 2


def sweep_one(q: Question, P: Params, key: str, spec: list, base: tuple | None) -> dict | None:
    """One question x one input: does it depend, and where does its verdict flip?"""
    ends = [evaluate(q, P.with_({key: x})) for x in ((spec[1:]) if isinstance(P[key], (bool, str)) else (spec[1], spec[2]))]
    if all(_same(e, base) for e in ends):
        return None
    pts = _points(P, key, spec)
    vals = [(x, evaluate(q, P.with_({key: x}))) for x in pts]
    out = {"key": key, "flips": [], "range": (spec[1], spec[2]) if len(spec) == 3 and not isinstance(P[key], (bool, str))
           else tuple(spec[1:]), "errors": sum(1 for _, e in vals if e is None)}
    b0 = side(base)
    if isinstance(P[key], (bool, str)):
        for x, e in vals:
            if e is not None and side(e) != b0:
                out["flips"].append({"at": x, "to": side(e)})
    else:
        seq = [(x, side(e)) for x, e in vals if e is not None]
        for (x1, s1), (x2, s2) in zip(seq, seq[1:]):
            if s1 != s2:
                out["flips"].append({"at": _flip_point(q, P, key, x1, x2, s1), "from": s1, "to": s2})
        if not out["flips"] and any(s != b0 for _, s in seq):
            out["flips"].append({"at": next(x for x, s in seq if s != b0), "to": next(s for _, s in seq if s != b0)})
    # direction that moves the margin toward the other verdict, for the joint check
    if base and base[0] == "margin":
        mv = [(e[1], x) for x, e in vals if e is not None and e[0] == "margin"]
        if mv:
            out["toward"] = (min(mv)[1] if base[1] > 0 else max(mv)[1])
    return out


def _task(args: tuple) -> tuple:
    qid, key, overrides = args
    P = load().with_(overrides) if overrides else load()
    q = load_all()[qid]
    base = evaluate(q, P)
    return qid, key, sweep_one(q, P, key, sweepable(P)[key], base)


def _joint(args: tuple) -> tuple:
    qid, moves, overrides = args
    P = load().with_(overrides) if overrides else load()
    q = load_all()[qid]
    return qid, side(evaluate(q, P.with_(moves)))


def _timing(q: Question, P: Params) -> float:
    import time
    t = time.time()
    evaluate(q, P)
    return time.time() - t


def run(P: Params | None = None, workers: int | None = None, qids: list[str] | None = None) -> dict[str, dict]:
    """{qid: {...}} for every non-slow question. P defaults to params.toml; overrides travel to the workers."""
    base_P = load()
    P = P or base_P
    overrides = {k: v for k, v in P.items() if base_P.get(k) != v}
    R = load_all()
    S = sweepable(P)
    jobs, info = [], {}
    for qid, q in R.items():
        if q.slow or (qids and qid not in qids):
            continue
        base = evaluate(q, P)
        keys = list(S)
        if not q.margin and _timing(q, P) > SLOW_S:
            keys = [k for k in keys if k in q.params]
        info[qid] = {"base": base, "side": side(base), "deps": [], "flips": [], "joint": None, "swept": len(keys),
                     "verdict": None}
        jobs += [(qid, k, overrides) for k in keys]
    workers = workers or min(8, os.cpu_count() or 1)
    ctx = mp.get_context("fork") if "fork" in mp.get_all_start_methods() else None
    if workers > 1 and ctx is not None:
        with ProcessPoolExecutor(max_workers=workers, mp_context=ctx) as ex:
            res = list(ex.map(_task, jobs, chunksize=4))
    else:
        res = [_task(j) for j in jobs]
    for qid, key, r in res:
        if r is None:
            continue
        info[qid]["deps"].append(r)
        if r["flips"]:
            info[qid]["flips"].append(r)
    jj = []
    for qid, d in info.items():
        if d["flips"] or not d["base"] or d["base"][0] != "margin":
            continue
        moves = {r["key"]: r["toward"] for r in d["deps"] if "toward" in r}
        if moves:
            jj.append((qid, moves, overrides))
    if jj:
        if workers > 1 and ctx is not None:
            with ProcessPoolExecutor(max_workers=workers, mp_context=ctx) as ex:
                jr = list(ex.map(_joint, jj))
        else:
            jr = [_joint(j) for j in jj]
        for qid, s in jr:
            info[qid]["joint"] = {"side": s, "moves": dict(next(m for q_, m, _ in jj if q_ == qid))}
    for qid, d in info.items():
        d["status"] = status(d, P)
    return info


def status(d: dict, P: Params) -> str:
    """FIRM holds / FIRM breaks / FIRM depends / UNDECIDED."""
    s = d["side"]
    if s is None:
        return "ERROR"
    if d["flips"]:
        return "UNDECIDED"
    if d["joint"] and d["joint"]["side"] not in (None, s):
        return "UNDECIDED"
    if s == "depends":
        return "UNDECIDED" if d["deps"] else "FIRM depends"
    return f"FIRM {s}"


def settle(P: Params, key: str) -> str:
    m = P.meta.get(key, {})
    return m.get("settle", "measure" if m.get("cls") == "MEASURED" else "decide")


def explain(d: dict, P: Params) -> str:
    """One line: what flips it and what would settle it."""
    if d["status"].startswith("FIRM"):
        n = len(d["deps"])
        return f"no swept input flips it ({n} unmeasured input{'s' if n != 1 else ''} move the number, none the verdict)"
    parts = []
    for r in sorted(d["flips"], key=lambda r: r["key"]):
        f = r["flips"][0]
        at = f["at"]
        at = f"{short(at[0])}-{short(at[1])}" if isinstance(at, tuple) else short(at)
        cls = P.meta.get(r["key"], {}).get("cls", "")
        head = f"`{r['key']}` ({cls.lower()}, default {short(P[r['key']])}, {settle(P, r['key'])}): "
        if "from" in f:
            parts.append(head + f"{f['from']} below {at}, {f['to']} above")
        else:
            parts.append(head + f"{f['to']} at {at}")
    if not parts and d["joint"]:
        parts.append("no single input flips it; all " + str(len(d["joint"]["moves"])) + " dependent inputs at their worst "
                     "ends together flip it to " + str(d["joint"]["side"]))
    if not parts and d["side"] == "depends":
        parts.append("the question's own verdict is conditional; it reads " +
                     ", ".join(f"`{r['key']}`" for r in d["deps"][:6]) + (" ..." if len(d["deps"]) > 6 else ""))
    return "; ".join(parts)


def first_settler(d: dict, P: Params) -> tuple[str | None, str | None]:
    """The one measurement or decision that would settle it: the flipping input whose flip point is nearest its default
    (relative), preferring things that can be measured."""
    if not d["flips"]:
        if d["status"] == "UNDECIDED" and d["deps"]:
            k = d["deps"][0]["key"]
            return k, settle(P, k)
        return None, None
    best, score = None, math.inf
    for r in d["flips"]:
        at = r["flips"][0]["at"]
        v = P[r["key"]]
        if isinstance(at, tuple) or isinstance(v, (bool, str)) or not isinstance(at, (int, float)):
            s = 1.0
        else:
            s = abs(math.log(max(abs(at), 1e-12) / max(abs(v), 1e-12))) if v and at else abs(at - v)
        s += 0.0 if settle(P, r["key"]) == "measure" else 0.01
        if s < score:
            best, score = r["key"], s
    return best, settle(P, best)
