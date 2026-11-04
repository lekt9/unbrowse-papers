"""Question registry. Each question is a scenario with the question in plain words,
its assumptions (parameter keys, shown with value and source), a metric, a pass
threshold, a result and a verdict: holds / breaks / depends on X.

Question modules (calc/questions/) register with the `@question` decorator. This module never imports them:
`calc.questions.load_all()` imports every question module, in report order, and returns `registered()`."""
import math
from dataclasses import dataclass, field
from typing import Callable

GROUPS = ("map", "growth", "chat", "redteam", "market", "past", "new", "pos", "analysis", "flywheel", "ring",
          "proposals")

_REGISTRY: dict[str, "Question"] = {}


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


def registered() -> dict[str, Question]:
    """The questions registered so far, id -> Question, in registration order. Use calc.questions.load_all() to get
    every question; this alone only sees the modules already imported."""
    return dict(_REGISTRY)
