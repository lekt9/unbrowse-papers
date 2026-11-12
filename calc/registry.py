"""Question registry. Each question is a scenario with the question in plain words,
its assumptions (parameter keys, shown with value and source), a metric, a pass
threshold, a result and a verdict: holds / breaks / depends on X.

Question modules (calc/questions/) register with the `@question` decorator. This module never imports them:
`calc.questions.load_all()` imports every question module, in report order, and returns `registered()`."""
import math
from dataclasses import dataclass, field
from typing import Callable

GROUPS = ("economy", "map", "growth", "chat", "redteam", "market", "past", "new", "pos", "analysis", "flywheel",
          "ring", "proposals")

_REGISTRY: dict[str, "Question"] = {}

# Questions kept as history: they model a mechanism the spec has since retired. They still run and reproduce their
# past results; the current economy is V1-V10 (questions/economy.py) and D1.
HISTORY = {
    "R1": "ring seats, removed by spec §51", "R2": "ring seats, removed by spec §51",
    "G2": "per-seat fee, seats removed by spec §51", "S2": "key-share seats, removed by spec §51",
    "Q3": "starter grants; no onboarding UNB since spec §70.1 and §76", "Q4": "a sized bond; the bond is stake only since spec §85",
    "Q8": "pos_seats, removed by spec §51", "Q9": "pos_seats, removed by spec §51", "Q10": "pos_seats, removed by spec §51",
    "Q11": "pos_seats, removed by spec §51", "Q12": "pos_seats, removed by spec §51", "Q13": "pos_seats, removed by spec §51",
    "Q14": "pos_seats, removed by spec §51", "X1": "the seat KPI, seats removed by spec §51",
    "X4": "grant farming; no grants since spec §70.1 and §76",
    "F1": "flywheel vs seat security, seats removed by spec §51; the current loops are V9",
    "F2": "flywheel vs seat security, seats removed by spec §51", "F3": "flywheel vs seat security, seats removed by spec §51",
    "F4": "flywheel vs seat security, seats removed by spec §51", "F5": "flywheel vs seat security, seats removed by spec §51",
    "F6": "flywheel vs seat security, seats removed by spec §51",
    "S4": "the Draft 50 bounty match, replaced by spec §80 (D1)",
    "S5": "the earned refund right, replaced by the free-failure cap (spec §70.1), which decide.failed-fetch-always-free (12 Nov 2026) removed: no failed line is charged, counted or capped",
    "E4": "the earned refund right, replaced by the free-failure cap (spec §70.1), which decide.failed-fetch-always-free (12 Nov 2026) removed: no failed line is charged, counted or capped",
    "S6": "the pledge re-trigger; the bond is stake only since spec §85",
    "E3": "reputation from failure reports; no ratings since spec §78", "E9": "review farms; no ratings since spec §78",
    "E5": "withholding holders, removed by spec §51", "E7": "trial credits, removed by spec §70.1 and §76",
    "H1": "key holders paid on passed lines; seats removed by spec §51, the 5% is the serving share",
    "H2": "key holders paid on passed lines; seats removed by spec §51", "B1": "capacity scaled by a bond price; no bond price since spec §85",
    "N2": "keys left unheld, seats removed by spec §51", "N3": "seat bonds, removed by spec §51",
    "N4": "dollar anchors read by TWAP; none since spec §48 and §85", "P2": "the Draft 56 50% public pool; 67% since spec §68",
    "P3": "pledges; the bond is stake only since spec §85", "P11": "partner allocation, retired by spec §73",
}


@dataclass
class Result:
    answer: str                       # one plain-English paragraph, result first
    verdict: str                      # "holds" | "breaks" | "depends on ..."
    metric: float = math.nan          # the number the threshold is applied to
    numbers: list = field(default_factory=list)   # [(label, formatted value)] or [(label, value, key)], see below
    table: str = ""                   # optional markdown table
    changed: list = field(default_factory=list)   # [(what, old, draft 51)] for the missed pass
    cite: str = ""                    # the part of `answer` a paper claim quotes (missed.paper_claims)
    values: dict = field(default_factory=dict)    # key -> value for numbers other modules read

    def __post_init__(self):
        """A numbers row (label, value, key) is also published as values[key], so a reader (missed.py) looks a number
        up by a stable key rather than by its display label. A tuple value is shown joined with ' / '."""
        rows = []
        for label, value, *key in self.numbers:
            rows.append((label, " / ".join(value) if isinstance(value, tuple) else value))
            if key:
                self.values[key[0]] = value
        self.numbers = rows


@dataclass
class Question:
    """A registered question. `fn(P)` answers it in full; `margin(P)`, when given, is the same test as one number
    (> 0 means the threshold is met), cheap enough for the sweeps in missed.py and undecided.py to call often."""
    id: str
    group: str                        # one of GROUPS
    title: str
    ask: str
    params: list                      # parameter keys this question reads
    assumptions: list                 # extra assumptions in words
    metric: str
    threshold: str
    fn: Callable[..., Result]
    margin: Callable[..., float] | None = None
    knobs: list = field(default_factory=list)   # [(param key, low, high)] plausible range
    slow: bool = False
    source: str = ""


def question(id, group, title, ask, params, metric, threshold, assumptions=(), margin=None, knobs=(),
             slow=False, source=""):
    """Register the decorated function as question `id`; `group` must be one of GROUPS."""
    if group not in GROUPS:
        raise ValueError(f"question {id}: group {group!r} is not one of {', '.join(GROUPS)}")
    if id in _REGISTRY:
        raise ValueError(f"question {id} is registered twice")

    def deco(fn):
        _REGISTRY[id] = Question(id, group, title, ask, list(params), list(assumptions), metric, threshold,
                                 fn, margin, list(knobs), slow, source)
        return fn
    return deco


# What a model raises for an input outside what it handles: a division by zero or an overflow at an extreme, a math
# domain error. The sweeps (missed.py, undecided.py) record these as "fails at P"; any other exception is a bug in a
# question and propagates.
DOMAIN_ERRORS = (ArithmeticError, ValueError)


def margin_at(q: Question, P) -> float | None:
    """q.margin(P) as a float; None when the question has no margin, the margin is not a number or NaN, or the model
    raises one of DOMAIN_ERRORS at P."""
    if not q.margin:
        return None
    try:
        v = q.margin(P)
    except DOMAIN_ERRORS:
        return None
    return float(v) if isinstance(v, (int, float)) and not math.isnan(v) else None


def registered() -> dict[str, Question]:
    """The questions registered so far, id -> Question, in registration order. Use calc.questions.load_all() to get
    every question; this alone only sees the modules already imported."""
    return dict(_REGISTRY)
