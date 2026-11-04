"""The registered questions, one module per group of questions.

MODULES is the order questions appear in REPORT.md and `calc list`. tests/test_questions.py checks that every module
in this folder is listed, so a new module cannot be silently left out."""
import importlib

from ..registry import Question, registered

MODULES = ("map", "ring", "growth", "chat", "redteam", "market", "past", "new", "pos", "analysis", "flywheel",
           "proposals", "bounty", "economy", "stakebid", "psych", "scurve", "accelerate", "system", "curation")


def load_all() -> dict[str, Question]:
    """Every question, id -> Question, in the order of MODULES."""
    for name in MODULES:
        importlib.import_module(f"{__name__}.{name}")
    return registered()
