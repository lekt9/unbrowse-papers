"""stake-share run_coverage.py: every scenario runs on the model and returns every row the runner's table prints."""
import unittest
from dataclasses import replace

import sim
import run_coverage


class Runner(unittest.TestCase):
    def test_scenarios_yield_the_table_rows(self):
        ss = sim
        runner = run_coverage
        scenarios = runner.SCENARIOS
        self.assertTrue(scenarios)
        keys = {k for k, _, _ in runner.ROWS}
        for name, p in scenarios.items():
            out = ss.summarise(p, *ss.run(replace(p, days=20, seed=1)))
            missing = keys - set(out)
            self.assertFalse(missing, (name, missing))
            for k in keys:
                fmt = next(f for kk, _, f in runner.ROWS if kk == k)
                fmt.format(out[k])                       # every cell formats
