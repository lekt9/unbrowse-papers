"""Run every simulation test: sim/test_simkit.py and each sim/<folder>/test_*.py (and scripts/test_*.py).

    python3 -I sim/test_sims.py            # prints SIM_CHECK_PASSED

Each folder's tests sit next to the model they test and import it plainly (`import sim`). This runner puts the
folder on sys.path and drops another folder's modules before loading each test file (every folder has its own
sim.py), and loads the test files under unique module names. Run them through this file, not one by one. Tests that need numpy or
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


def use_folder(folder: pathlib.Path) -> None:
    """Put `folder` first on sys.path and drop modules another experiment folder loaded (each has its own sim.py,
    run.py ...), so the test file's plain `import sim` gets this folder's."""
    for name, mod in list(sys.modules.items()):
        f = getattr(mod, "__file__", None)
        if f and pathlib.Path(f).parent.parent == SIM and pathlib.Path(f).parent != folder:
            del sys.modules[name]
    sys.path.insert(0, str(folder))


def suite() -> unittest.TestSuite:
    s = unittest.TestSuite()
    sys.path.insert(0, str(SIM))                      # simkit
    for path in test_files():
        use_folder(path.parent)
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
