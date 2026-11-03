"""Question registry. Each question is a scenario with the question in plain words,
its assumptions (parameter keys, shown with value and source), a metric, a pass
threshold, a result and a verdict: holds / breaks / depends on X."""
import math
from dataclasses import dataclass, field

REGISTRY = {}


@dataclass
class Result:
    answer: str                       # one plain-English paragraph, result first
    verdict: str                      # "holds" | "breaks" | "depends on ..."
    metric: float = math.nan          # the number the threshold is applied to
    numbers: list = field(default_factory=list)   # [(label, formatted value)]
    table: str = ""                   # optional markdown table
    changed: list = field(default_factory=list)   # [(what, old, draft 51)] for the missed pass


@dataclass
class Question:
    id: str
    group: str                        # map | growth | chat | redteam | market | past | new | pos | analysis | flywheel | ring | proposals
    title: str
    ask: str
    params: list                      # parameter keys this question reads
    assumptions: list                 # extra assumptions in words
    metric: str
    threshold: str
    fn: object
    margin: object = None             # P -> float; > 0 means the threshold is met
    knobs: list = field(default_factory=list)   # [(param key, low, high)] plausible range
    slow: bool = False
    source: str = ""


def question(id, group, title, ask, params, metric, threshold, assumptions=(), margin=None, knobs=(),
             slow=False, source=""):
    def deco(fn):
        REGISTRY[id] = Question(id, group, title, ask, list(params), list(assumptions), metric, threshold,
                                fn, margin, list(knobs), slow, source)
        return fn
    return deco


# ------------------------------------------------------------ formatting
def usd(x, d=2):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "n/a"
    if isinstance(x, float) and math.isinf(x):
        return "unbounded (drains the pool)"
    if abs(x) >= 1000:
        return f"${x:,.0f}"
    if abs(x) >= 0.01 or x == 0:
        return f"${x:,.{d}f}"
    return f"${x:.6f}".rstrip("0")


def pct(x, d=0):
    if x is None or (isinstance(x, float) and (math.isnan(x) or math.isinf(x))):
        return "n/a"
    return f"{100 * x:.{d}f}%"


def num(x, d=0):
    if isinstance(x, float) and math.isinf(x):
        return "inf"
    return f"{x:,.{d}f}"


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def load_all():
    from .questions import map, growth, chat, redteam, market, past, new, pos, analysis, flywheel, ring, proposals, bounty  # noqa: F401  (registers)
    return REGISTRY
