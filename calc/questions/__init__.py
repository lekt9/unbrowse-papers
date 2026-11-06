"""The registered questions, one module per group of questions.

MODULES is the order questions appear in REPORT.md and `calc list`. tests/test_questions.py checks that every module
in this folder is listed, so a new module cannot be silently left out."""
import importlib

from ..registry import Question, registered

MODULES = ("map", "ring", "growth", "chat", "redteam", "market", "past", "new", "pos", "analysis", "flywheel",
           "proposals", "bounty", "economy", "stakebid", "psych", "scurve", "accelerate", "system", "curation")


def load_all() -> dict[str, Question]:
    """Every question, id -> Question, in the order of MODULES (and, within a module, the order it defines them),
    whichever order the modules happened to be imported in."""
    for name in MODULES:
        importlib.import_module(f"{__name__}.{name}")
    rank = {f"{__name__}.{name}": i for i, name in enumerate(MODULES)}
    return dict(sorted(registered().items(), key=lambda kv: rank.get(kv[1].fn.__module__, len(MODULES))))
