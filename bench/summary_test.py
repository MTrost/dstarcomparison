#!/usr/bin/env python3
"""bench/summary.py reproduces the letter's numbers from results/vm-20261207 (as shipped), and keeps
the primary page-cache configurations apart from the extras.

    python3 bench/summary_test.py
"""
import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def summarize(*roots):
    with tempfile.TemporaryDirectory() as out:
        subprocess.run([sys.executable, str(ROOT / "bench/summary.py"), *map(str, roots), "--out", out], check=True)
        rows = list(csv.DictReader(open(Path(out) / "summary.csv")))
        return rows, (Path(out) / "summary.md").read_text()


class LetterResults(unittest.TestCase):
    def test_letter_numbers(self):
        rows, md = summarize(ROOT / "results/vm-20261207")
        rows = {(r["variant"], int(r["conns"])): r for r in rows}
        self.assertEqual({r["tier"] for r in rows.values()}, {"1vcpu-letter"})
        self.assertEqual(len(rows), 3 * 18)
        # The letter measured every store as shipped: Go and Datastar with their page cache, Remix without.
        self.assertEqual({(v, r["kind"], r["cache"], r["as_shipped"]) for (v, _), r in rows.items()},
                         {("go", "letter", "on", "true"), ("tuned", "letter", "on", "true"),
                          ("remix", "letter", "off", "true")})
        peak = {}
        for (variant, conns), r in rows.items():
            if float(r["rps_median"]) > peak.get(variant, (0, 0))[0]:
                peak[variant] = (float(r["rps_median"]), conns)
        # The letter: Go peaks at 32,395 rps (256 connections), Remix at 675 (4).
        self.assertEqual(peak["go"], (32395, 256))
        self.assertEqual(peak["remix"], (675, 4))
        go = rows[("go", 256)]
        self.assertEqual((go["p50_ms_median"], go["app_busy_cores_median"], go["rss_peak_mb_median"]),
                         ("7.71", "0.915", "32"))
        self.assertIn("## The letter (as shipped): 1vcpu-letter", md)
        self.assertIn("| go | on | yes | 256 | 1 | 32,395 | 7.71 | 12.48 | 14.71 | 0.00 | 0.915 | 35,404 |  | 32 |  |", md)


class MatrixResults(unittest.TestCase):
    def test_primary_apart_from_extras(self):
        runs = [("1vcpu", "remix-cache-on", 1, "1", "on", False, 900), ("1vcpu", "remix-cache-on", 2, "1", "on", False, 1100),
                ("1vcpu", "remix-cache-off", 1, "0", "off", True, 600), ("2vcpu", "tuned-cache-off", 1, "0", "off", False, 5000),
                ("2vcpu", "tuned-w2", 1, None, "on", True, 9000)]
        with tempfile.TemporaryDirectory() as root:
            for tier, variant, rep, page_cache, cache, as_shipped, rps in runs:
                d = Path(root) / tier / variant / f"r{rep}"
                d.mkdir(parents=True)
                (d / "server-c64.json").write_text(json.dumps(
                    {"conns": 64, "rps": rps, "app_busy_cores": 1.0, "page_cache": page_cache, "cache": cache,
                     "as_shipped": as_shipped, "flags": []}))
            rows, md = summarize(root)
        got = {(r["tier"], r["variant"]): (r["kind"], r["cache"], r["as_shipped"], r["reps"], r["rps_median"]) for r in rows}
        self.assertEqual(got, {("1vcpu", "remix-cache-on"): ("primary", "on", "false", "2", "1000.0"),
                               ("1vcpu", "remix-cache-off"): ("primary", "off", "true", "1", "600"),
                               ("2vcpu", "tuned-cache-off"): ("primary", "off", "false", "1", "5000"),
                               ("2vcpu", "tuned-w2"): ("extra", "on", "true", "1", "9000")})
        sections = [line for line in md.splitlines() if line.startswith("## ")]
        self.assertEqual(sections, ["## Primary (page cache on and off, one worker): 1vcpu",
                                    "## Primary (page cache on and off, one worker): 2vcpu", "## Extras (as shipped): 2vcpu"])
        self.assertIn("| remix-cache-on | on | no | 64 | 2 | 1,000 (900–1,100) |", md)
        self.assertIn("| tuned-w2 | on | yes | 64 | 1 | 9,000 |", md)


if __name__ == "__main__":
    unittest.main()
