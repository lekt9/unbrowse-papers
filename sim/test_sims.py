"""Run every simulation test: sim/test_simkit.py and each sim/<folder>/test_*.py (and scripts/test_*.py).

    python3 -I sim/test_sims.py            # prints SIM_CHECK_PASSED

Each folder's tests sit next to the model they test. Folders all have their own sim.py, so the test files are loaded
under unique module names here, and each drops the previous folder's sim from the module cache before importing
its own. Tests that need numpy or
scipy skip without them; CI installs both. A pinned number changes only with a deliberate change to that simulation,
in the same commit, with the reason in it.
"""
import importlib.util
import pathlib
import sys
import unittest

SIM = pathlib.Path(__file__).resolve().parent


def test_files() -> list[pathlib.Path]:
    return [SIM / "test_simkit.py"] + sorted(SIM.glob("*/test_*.py")) + sorted(SIM.glob("*/scripts/test_*.py"))


def suite() -> unittest.TestSuite:
    s = unittest.TestSuite()
    for path in test_files():
        name = "simtest_" + "_".join(path.relative_to(SIM).with_suffix("").parts).replace("-", "_")
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        s.addTests(unittest.defaultTestLoader.loadTestsFromModule(mod))
    return s


if __name__ == "__main__":
    res = unittest.TextTestRunner(verbosity=1).run(suite())
    if res.wasSuccessful():
        print(f"SIM_CHECK_PASSED ({res.testsRun} tests, {len(res.skipped)} skipped, {len(test_files())} files)")
    sys.exit(0 if res.wasSuccessful() else 1)
