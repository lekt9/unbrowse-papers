"""stake-share run_verify.py: every scenario runs on the model and returns every row the runner's table prints."""
import os
import sys
import unittest
from dataclasses import replace

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import simkit  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for _name in ("sim", "run_verify"):              # every folder has its own sim.py: drop another folder's from the cache
    sys.modules.pop(_name, None)
import sim  # noqa: E402
import run_verify  # noqa: E402

FOLDER = "stake-share-2026-10-28"


class Runner(unittest.TestCase):
    def test_scenarios_yield_the_table_rows(self):
        ss = sim
        runner = run_verify
        scenarios = {n: ss.Params(**runner.POOL, calls_day=20_000, **kw) for n, kw in runner.SCEN.items()}
        self.assertTrue(scenarios)
        keys = {k for k, _, _ in runner.ROWS}
        for name, p in scenarios.items():
            out = ss.summarise(p, *ss.run(replace(p, days=20, seed=1)))
            missing = keys - set(out)
            self.assertFalse(missing, (name, missing))
            for k in keys:
                fmt = next(f for kk, _, f in runner.ROWS if kk == k)
                fmt.format(out[k])                       # every cell formats


if __name__ == "__main__":
    unittest.main()
