#!/usr/bin/env python3
"""bench/export.py on a tiny synthetic run: private fields dropped, report unchanged, scan enforced.

    python3 bench/export_test.py
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import export  # noqa: E402

HOST = "bench-host-1234"


def run(*args):
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True)


def make(root):
    m = root / "matrix"
    for cid, rps in (("1vcpu/remix-cache-off", 100), ("1vcpu/remix-bun-cache-off", 200)):
        d = m / cid / "r1"
        d.mkdir(parents=True)
        (d / "server-c256.json").write_text(json.dumps({
            "conns": 256, "rps": rps, "error_pct": 0, "p99_ms": 10, "app_busy_per_vcpu": [1.0], "flags": [],
            "procs_cpu": [{"pid": 41, "ppid": 1, "role": "main", "cpu_s": 15}], "hostname": HOST}))
        (d / "oha-c256.json").write_text(json.dumps({"summary": {"total": 15}, "errorDistribution": {},
                                                      "statusCodeDistribution": {"200": 9}, "host": HOST}))
        (d / "identity.json").write_text(json.dumps({
            "ok": True, "env": {"STORE": "remix", "HOME": "/root"}, "nofile": [{"pid": 41, "soft": "65536"}],
            "processes": [{"pid": 41, "cmdline": f"node --host {HOST}", "role": "app", "runtime": "node"}],
            "container": {"id": "abc", "cpuset": "0"}, "params": {"data_template": HOST, "memory": "6g"}}))
        (d / "store.log").write_text(f"listening on {HOST}\n")
    (m / "runs.jsonl").write_text(json.dumps({"rep": 1, "id": "1vcpu/remix-cache-off", "status": "ok", "vm": HOST}) + "\n")
    (m / "meta.json").write_text(json.dumps({"date": "d", "controller": f"Linux {HOST}", "runtimes": "bun /nix/store/x-bun/bin/bun 1.4.4",
                                             "lscpu": {"lscpu": [{"field": "CPU(s):", "data": "8"}]}}))


class Export(unittest.TestCase):
    def test_projection(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, out = Path(tmp) / "raw", Path(tmp) / "pub"
            make(src)
            r = run(HERE / "export.py", src, out, "--rev", "abc1234")
            self.assertEqual(r.returncode, 0, r.stderr)
            text = "".join(f.read_text() for f in out.rglob("*") if f.is_file())
            self.assertNotIn(HOST, text)
            self.assertNotIn("/root", text)
            self.assertFalse(list(out.rglob("store.log")))
            meta = json.loads((out / "matrix" / "meta.json").read_text())
            self.assertEqual(meta["runtimes"], ["bun 1.4.4"])
            self.assertEqual(meta["harness_rev"], "abc1234")
            ident = json.loads((out / "matrix/1vcpu/remix-cache-off/r1/identity.json").read_text())
            self.assertEqual(ident["processes"], [{"role": "app", "runtime": "node"}])
            self.assertEqual(ident["nofile_soft"], ["65536"])
            reports = [run(HERE / "report.py", d, "--out", Path(tmp) / f"{d.name}.md") for d in (src, out)]
            self.assertEqual([r.returncode for r in reports], [0, 0], [r.stderr for r in reports])
            self.assertEqual((Path(tmp) / "raw.md").read_text().replace("raw", "pub"), (Path(tmp) / "pub.md").read_text())

    def test_denied_export_writes_nothing_and_never_prints_the_hit(self):
        sentinel = "gh" + "p_" + "Zq9SENTINELvalue" * 2
        with tempfile.TemporaryDirectory() as tmp:
            src, out = Path(tmp) / "raw", Path(tmp) / "pub" / "timing"
            make(src)
            p = src / "matrix/1vcpu/remix-cache-off/r1/server-c256.json"
            p.write_text(json.dumps({**json.loads(p.read_text()), "store": sentinel}))
            out.mkdir(parents=True)
            (out / "previous").write_text("an earlier clean copy")
            r = run(HERE / "export.py", src, out, "--deny", "SENTINEL")
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("matrix/1vcpu/remix-cache-off/r1/server-c256.json:", r.stderr)
            self.assertIn("credential", r.stderr)
            for stream in (r.stdout, r.stderr):
                self.assertNotIn("SENTINEL", stream)
                self.assertNotIn(tmp, stream)
            self.assertEqual([f.name for f in out.iterdir()], ["previous"])
            self.assertEqual([d.name for d in out.parent.iterdir()], ["timing"])

    def test_cwv_report_keeps_tables_and_first_error_only(self):
        home = "/" + "home" + "/someone"
        raw = "\n".join(["Comparing:", "  - Datastar: http://127.0.0.1:8080", "## Desktop Cold Cache", "",
                         "| Route | A |", "| Home | 9ms |", "page.goto: Timeout 30000ms exceeded.",
                         f"    at measureLoad ({home}/bench.ts:1:2)", "  name: 'TimeoutError'",
                         "page.goto: second error"])
        self.assertEqual(export.cwv_report(raw), "## Desktop Cold Cache\n\n| Route | A |\n| Home | 9ms |\n"
                                                "page.goto: Timeout 30000ms exceeded.\n")

    def test_scan(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "x.json"
            # Built from fragments, so this file itself holds no address, path or token the scan denies.
            ip, mail, home = ".".join(["10", "1", "2", "3"]), "a" + "@" + "example.com", "/" + "Users" + "/someone"
            f.write_text(f'"{ip} 127.0.0.1 {mail} {home} gh' + "p_" + "a" * 24 + '"')
            found = "\n".join(export.scan(Path(tmp)))
            for what in ("IP address", "e-mail address", "host, user or path", "credential"):
                self.assertIn(what, found)
            for value in ("127.0.0.1", ip, "example", "someone", "aaaa", tmp):
                self.assertNotIn(value, found)
            self.assertTrue(found.startswith("x.json:1: "))
            self.assertIn("denied by --deny", "\n".join(export.scan(Path(tmp), ["some" + "one"])))


if __name__ == "__main__":
    unittest.main()
