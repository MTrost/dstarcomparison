#!/usr/bin/env python3
"""bench/cwv_summary.py reads the letter's reports under load from results/cwv-load-20261207.

    python3 bench/cwv_summary_test.py
"""
import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class LetterReports(unittest.TestCase):
    def test_letter_reports(self):
        with tempfile.TemporaryDirectory() as out:
            subprocess.run([sys.executable, str(ROOT / "bench/cwv_summary.py"), str(ROOT / "results/cwv-load-20261207"),
                            "--out", out], check=True)
            rows = list(csv.DictReader(open(Path(out) / "summary-cwv.csv")))
            md = (Path(out) / "summary-cwv.md").read_text()
        runs = {(r["variant"], int(r["level"])): r["status"] for r in rows}
        self.assertEqual(len(runs), 22)
        # The letter's browser runs measured the stores as shipped: Go and Datastar with their page
        # cache, Remix without.
        self.assertEqual({(r["variant"], r["cache"], r["as_shipped"]) for r in rows},
                         {("go", "on", "true"), ("tuned", "on", "true"), ("remix", "off", "true")})
        self.assertEqual({k for k, s in runs.items() if s != "ok"}, {("remix", 512), ("remix", 1024)})
        # cwv-go-c256.md, Desktop Cold Cache: "| Home | 78.9ms / 148ms | 78.4ms / 140ms | ..."
        lcp = {r["route"]: (r["datastar"], r["remix"]) for r in rows
               if (r["variant"], r["level"], r["section"], r["metric"]) == ("go", "256", "desktop_cold", "lcp_ms")}
        self.assertEqual(lcp, {"Home": ("148", "140"), "Collection": ("124", "120"), "Category": ("132", "136"),
                               "Subcategory": ("120", "124"), "Product": ("148", "144")})
        self.assertIn("### Desktop cold LCP (ms)", md)
        self.assertIn("| go | 256 | 148 / 140 | 124 / 120 | 132 / 136 | 120 / 124 | 148 / 144 |", md)
        self.assertIn("| remix | off | yes | 512 | failed | page.goto: Timeout 30000ms exceeded. |  |", md)


if __name__ == "__main__":
    unittest.main()
