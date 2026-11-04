"""Question registry. Each question is a scenario with the question in plain words,
its assumptions (parameter keys, shown with value and source), a metric, a pass
threshold, a result and a verdict: holds / breaks / depends on X.

Question modules (calc/questions/) register with the `@question` decorator. This module never imports them:
`calc.questions.load_all()` imports every question module, in report order, and returns `registered()`."""
import functools
import math
from dataclasses import dataclass, field
from typing import Callable

from . import retired as _retired

GROUPS = ("map", "growth", "chat", "redteam", "market", "past", "new", "pos", "analysis", "flywheel", "ring",
          "proposals")

_REGISTRY: dict[str, "Question"] = {}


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
    retired: str = ""                 # why the spec retired the rule it models (calc/retired.py); "" = current


def question(id, group, title, ask, params, metric, threshold, assumptions=(), margin=None, knobs=(),
             slow=False, source=""):
    """Register the decorated function as question `id`; `group` must be one of GROUPS."""
    if group not in GROUPS:
        raise ValueError(f"question {id}: group {group!r} is not one of {', '.join(GROUPS)}")
    if id in _REGISTRY:
        raise ValueError(f"question {id} is registered twice")

    why = _retired.QUESTIONS.get(id, "")

    def deco(fn):
        run, mg = fn, margin
        if why:     # a historical question runs with its pinned values (retired.PIN)
            run = functools.wraps(fn)(lambda P, *a, **k: fn(_retired.pin(P), *a, **k))
            mg = (lambda P: margin(_retired.pin(P))) if margin else None
        _REGISTRY[id] = Question(id, group, title, ask, list(params), list(assumptions), metric, threshold,
                                 run, mg, list(knobs), slow, source, why)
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
