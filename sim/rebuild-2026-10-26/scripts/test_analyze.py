"""rebuild analyze.py on a synthetic run directory: a site passes only when the browser-off replay returns an
expected field; timings, memory, walks and model calls are read from the unit's logs; summary spreads add up."""
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
SITES = json.loads((HERE.parent / "sites.json").read_text())


def site_dir(run, site, *, replay, learn_ms, cpu, wall, mem, walks=1, model_calls=0, broken_json=False):
    d = run / site["id"]
    d.mkdir(parents=True)
    (d / "systemd.txt").write_text(f"Service runtime: {wall}s\nCPU time consumed: {cpu}s\nMemory peak: {mem}M\n")
    (d / "timing.env").write_text(f"LEARN_MS={learn_ms}\nNODE_START_MS=900\n")
    log = "[capture] tracked 40 HAR entries, 12 intercepted, 9 response bodies\n"
    log += "engine=core walk https://x (attempt 1)\n" * walks
    log += "POST https://api.openai.com/v1/chat/completions\n" * model_calls
    (d / "node-learn.log").write_text(log)
    (d / "replay.json").write_text("{not json" if broken_json else json.dumps(replay))
    return d


class Analyze(unittest.TestCase):
    def test_pass_rule_timings_and_summary(self):
        a, b, c = SITES[0], SITES[1], SITES[2]
        field = a["expected_fields"][0]
        with tempfile.TemporaryDirectory() as tmp:
            run = pathlib.Path(tmp)
            site_dir(run, a, replay={"result": {"items": [{field: "x"}]}}, learn_ms=4000, cpu=3.0, wall=10.0, mem=150,
                     walks=2, model_calls=1)
            site_dir(run, b, replay={"result": {"unrelated": 1}}, learn_ms=8000, cpu=5.0, wall=20.0, mem=300)
            site_dir(run, c, replay={}, learn_ms=1000, cpu=1.0, wall=2.0, mem=100, broken_json=True)
            out = subprocess.run([sys.executable, "-I", str(HERE / "analyze.py"), str(run)], capture_output=True,
                                 text=True, timeout=60)
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertIn("not valid JSON", out.stderr)                 # the broken replay is reported, not hidden
            rows = {r["id"]: r for r in map(json.loads, (run / "sites.jsonl").read_text().splitlines())}
            summary = json.loads((run / "summary.json").read_text())
        self.assertEqual(len(rows), 3)
        self.assertTrue(rows[a["id"]]["pass"])
        self.assertFalse(rows[c["id"]]["pass"])
        if b["expected_fields"]:
            self.assertFalse(rows[b["id"]]["pass"])                       # data without an expected field
        r = rows[a["id"]]
        self.assertEqual((r["learn_s"], r["unit_cpu_s"], r["unit_wall_s"], r["mem_peak_mb"]), (4.0, 3.0, 10.0, 150.0))
        self.assertEqual((r["har_entries"], r["page_calls"], r["core_walks"], r["model_calls"]), (40, 12, 2, 1))
        self.assertEqual(summary["sites"], 3)
        self.assertEqual(summary["passed"], 1 + int(not b["expected_fields"]))
        self.assertEqual(summary["unit_cpu_s_all"]["sum"], 9.0)
        self.assertEqual(summary["model_calls_total"], 1)


if __name__ == "__main__":
    unittest.main()
