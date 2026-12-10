#!/usr/bin/env python3
"""bench/report.py on a tiny synthetic matrix: paired ratios, the validity rule, the worker split.

    python3 bench/report_test.py
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def level(conns, rps, p99=10.0, flags=(), procs=None, rss=100):
    # At 1024, oha() reports 100 "Too many open files" of 1100 requests: error_pct as ramp.sh computes it.
    return {"conns": conns, "rps": rps, "error_pct": 9.09 if conns == 1024 else 0, "p99_ms": p99, "app_busy_cores": 1.0,
            "app_busy_per_vcpu": [1.0], "app_steal_pct": 3.0 if "steal" in flags else 0.5, "load_busy_pct": 10,
            "load_steal_pct": 0.1, "rss_peak_mb": rss, "procs_cpu": procs or [], "flags": list(flags)}


def oha(fd_errors=0):
    errors = {"aborted due to deadline": 5}
    if fd_errors:
        errors["Too many open files (os error 24)"] = fd_errors
    return {"summary": {"total": 15}, "statusCodeDistribution": {"200": 1000 - fd_errors}, "errorDistribution": errors}


def write(root, cid, rep, levels):
    d = root / "matrix" / cid / f"r{rep}"
    d.mkdir(parents=True)
    for lv in levels:
        (d / f"server-c{lv['conns']}.json").write_text(json.dumps(lv))
        (d / f"oha-c{lv['conns']}.json").write_text(json.dumps(oha(100 if lv["conns"] == 1024 else 0)))


def split(a, b):
    return [{"pid": 1, "ppid": 0, "role": "primary", "cpu_s": 0.0},
            {"pid": 2, "ppid": 1, "role": "worker", "cpu_s": a}, {"pid": 3, "ppid": 1, "role": "worker", "cpu_s": b}]


def row(md, first_cell, after):
    """The cells of the table row starting with first_cell, in the section after the heading `after`."""
    section = md[md.index(after):]
    line = next(l for l in section.splitlines() if l.startswith(f"| {first_cell} |"))
    return [c.strip() for c in line.strip("|").split("|")]


class SyntheticRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # remix: 100 then 200 rps at the best level; remix-bun twice that, except that its
            # 256 level in r2 restarted (store_changed: capped) with a higher number than its real peak.
            write(root, "1vcpu/remix-cache-off", 1, [level(256, 100, p99=40), level(1024, 90)])
            write(root, "1vcpu/remix-cache-off", 2, [level(256, 200, p99=40), level(1024, 180)])
            write(root, "1vcpu/remix-bun-cache-off", 1, [level(256, 200, p99=10, flags=["steal"]), level(1024, 180)])
            write(root, "1vcpu/remix-bun-cache-off", 2, [level(256, 9999, flags=["store_changed"]), level(1024, 400)])
            # r3 of remix-bun is still running: no runs.jsonl line, left out.
            write(root, "1vcpu/remix-bun-cache-off", 3, [level(256, 5000), level(1024, 5000)])
            write(root, "2vcpu/tuned-cache-on", 1, [level(256, 1000), level(1024, 1000)])
            write(root, "2vcpu/tuned-w2", 1, [level(256, 1500, procs=split(5, 20)), level(1024, 2000, procs=split(15, 15))])
            runs = [{"id": cid, "rep": rep, "status": "ok"} for cid, reps in
                    [("1vcpu/remix-cache-off", [1, 2]), ("1vcpu/remix-bun-cache-off", [1, 2]),
                     ("2vcpu/tuned-cache-on", [1]), ("2vcpu/tuned-w2", [1])] for rep in reps]
            (root / "matrix" / "runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in runs))
            subprocess.run([sys.executable, str(ROOT / "bench/report.py"), str(root)], check=True)
            cls.md = (root / "report.md").read_text()

    def test_validity(self):
        # One of four remix-bun levels is capped and one noisy; r3 is left out.
        cells = row(self.md, "Remix on Bun", "### Flags")
        self.assertEqual(cells[:7], ["Remix on Bun", "1", "1", "off", "4", "25%", "25%"])
        cells = row(self.md, "Remix on Bun", "### Repetitions")
        self.assertEqual(cells[5:8], ["2", "2", "repetition 3: no line in runs.jsonl (still running?)"])
        # 100 of 1100 requests at 1024 failed on oha's file-descriptor limit (the top two levels: 256, 1024).
        cells = row(self.md, "Remix on Node.js", "### Errors at the highest loads")
        self.assertEqual(cells[7:10], ["9.09", "0.00", "100"])
        # Reader-facing tables carry no data names; the data key maps them.
        body = self.md[:self.md.index("## Data key")]
        for name in ("remix-bun", "tuned", "1vcpu", "-w2", "cache-off"):
            self.assertNotIn(name, body)
        self.assertIn("| Remix on Bun | `remix-bun` |", self.md)

    def test_paired_ratios(self):
        # Peak: r1 200/100 (noisy), r2 400 (1024; the capped 256 is skipped) / 200 -> 2.00.
        # rps @256: r1 2.00, r2 capped. p99 @256: 10/40.
        # Runtime effect: Bun ÷ Node.js, i.e. remix-bun over remix.
        cells = row(self.md, "Remix", "### (a) Runtime")
        self.assertEqual(cells[:5], ["Remix", "1", "off", "2.00 †1", "2.00 †1 ‡1"])
        cells = row(self.md, "Remix", "p99 latency, ratio:")
        self.assertEqual(cells[3], "0.25 †1 ‡1")
        cells = row(self.md, "Remix on Bun", "### Throughput (req/s)")
        self.assertEqual(cells[4:6], ["300 (200–400) †1", "256, 1,024"])

    def test_cluster(self):
        cells = row(self.md, "Datastar on Bun", "### (d) Workers")
        self.assertEqual(cells[1:5], ["on", "2.00", "1.50", "2.00"])
        # Worker split at 256: 5 and 20 CPU seconds -> 80 / 20 %, flagged; at 1024 an even split.
        section = self.md[self.md.index("Worker CPU split"):]
        rows = [l for l in section.splitlines() if l.startswith("| Datastar on Bun | ")][:2]
        cells = [[c.strip() for c in l.strip("|").split("|")] for l in rows]
        self.assertEqual([c[1:3] + c[5:] for c in cells],
                         [["256", "80.0 / 20.0", "a worker at 20.0 %"], ["1,024", "50.0 / 50.0", ""]])


if __name__ == "__main__":
    unittest.main()
