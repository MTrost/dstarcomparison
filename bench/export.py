#!/usr/bin/env python3
"""Public copy of a timed run: an allowlisted projection of its results, then a privacy scan.

Copies only the fields report.py and a reader need, file by file, into the same layout, so
`python3 bench/report.py <out>` gives the same report as on the raw run. Everything else (store and
setup logs, raw probes, process ids and command lines, container ids, host names, kernel strings,
the aborted and pilot runs, VM logs, browser stack traces) is left out. Fails when a written file matches a denied pattern.

    python3 bench/export.py results/timing-<date> <out> [--rev <harness revision>] [--deny <regex>]...

--deny adds patterns of your own (user name, VM names) to the scan without writing them here.
"""
import argparse
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

LEVEL_DIRS = ("matrix", "fullramp", "cwv")
SERVER_KEYS = ["conns", "seconds", "rps", "error_pct", "p50_ms", "p95_ms", "p99_ms", "cpu_cores",
               "store_cgroup_cores", "rss_peak_mb", "store", "workers", "app_vcpus", "page_cache", "cache",
               "as_shipped", "app_busy_cores", "app_busy_per_vcpu", "app_steal_pct", "load_busy_cores",
               "load_busy_pct", "load_steal_pct", "load_cgroup_cores", "store_procs", "store_threads",
               "procs_cpu", "oha_exit", "flags"]
OHA_KEYS = ["summary", "rps", "latencyPercentiles", "firstBytePercentiles", "responseTimeHistogram",
            "firstByteHistogram", "details", "statusCodeDistribution", "errorDistribution"]
IDENTITY_KEYS = ["ok", "problems", "store", "workers", "rep", "page_cache", "cache", "as_shipped", "app_cpus",
                 "app_vcpus", "load_cpus", "expected_runtime", "runtime_processes", "process_count",
                 "thread_count", "env", "routes", "preflight"]
PROCESS_KEYS = ["role", "runtime", "threads", "cpus"]
CONTAINER_KEYS = ["cpuset", "memory_bytes", "network", "image_id"]
PARAMS_KEYS = ["mode", "image_id", "oha_image", "helper_image", "store_net", "memory", "extra_env"]
ENV_KEYS = re.compile(r"^(STORE|WORKERS|GOMAXPROCS|NODE_ENV|PAGE_CACHE[A-Z_]*)$")
RUN_KEYS = ["rep", "id", "kind", "tier", "app_cpus", "store", "workers", "page_cache", "cache", "as_shipped",
            "status", "exit", "started", "ended"]
ORDER_KEYS = ["seed", "shuffle", "awk", "configs", "reps"]
PROBE_KEYS = ["date", "app_cpus", "load_cpus", "seconds", "helper_image", "meaning", "idle", "load_busy"]
LSCPU_FIELDS = {"Architecture:", "CPU(s):", "Vendor ID:", "Model name:", "Thread(s) per core:",
                "Core(s) per socket:", "Socket(s):", "Hypervisor vendor:", "Virtualization type:",
                "L1d cache:", "L1i cache:", "L2 cache:", "L3 cache:"}
DOCKER_INFO_KEYS = ["server_version", "os", "ncpu", "mem_total", "cgroup_driver", "cgroup_version", "runtime"]
LEVEL_FILE = re.compile(r"^(server|oha)-c\d+\.json$")
CWV_LEVEL_KEYS = ["tier", "variant", "store", "workers", "level", "page_cache", "cache", "as_shipped", "app_cpus",
                  "cwv_cpus", "load_cpus", "runs", "cwv_args", "status", "bench_exit", "report", "error",
                  "reason", "started", "ended", "oha_rps", "oha_exit", "flags"]
# Lines of a bench.ts report that cwv_summary.py reads: headings, table rows, and the first error line
# (cwv_summary.ERROR); stack traces, log chatter and URLs are left out.
CWV_LINE = re.compile(r"^(#|\||\s*$)")
CWV_ERROR = re.compile(r"^[A-Za-z]+\.[A-Za-z]+: |Error: ")
WATCHDOG = "stopped-by-watchdog.tsv"

# Denied in any written file: host and VM names, home directories, private addresses, credentials.
DENY = [
    (re.compile(r"olwd-(time|val)-|\.exe\.xyz|/(Users|home|root)/|~\/"), "host, user or path"),
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z.]{2,}"), "e-mail address"),
    (re.compile(r"BEGIN [A-Z ]*PRIVATE KEY|gh[pousr]_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|xox[abprs]-|Bearer\s"), "credential"),
    (re.compile(r"\b(?!127\.0\.0\.1\b|0\.0\.0\.0\b)(\d{1,3}\.){3}\d{1,3}\b"), "IP address"),
]


def pick(d, keys):
    return {k: d[k] for k in keys if k in d}


def server(d):
    out = pick(d, SERVER_KEYS)
    out["procs_cpu"] = [pick(p, ["role", "cpu_s"]) for p in d.get("procs_cpu") or []]
    return out


def identity(d):
    out = pick(d, IDENTITY_KEYS)
    out["env"] = {k: v for k, v in (d.get("env") or {}).items() if ENV_KEYS.match(k)}
    out["processes"] = [pick(p, PROCESS_KEYS) for p in d.get("processes") or []]
    out["helpers"] = [pick(p, PROCESS_KEYS) for p in d.get("helpers") or []]
    out["nofile_soft"] = sorted({n.get("soft") for n in d.get("nofile") or []})
    out["container"] = pick(d.get("container") or {}, CONTAINER_KEYS)
    out["params"] = pick(d.get("params") or {}, PARAMS_KEYS)
    return out


def meta(d, rev):
    out = pick(d, ["date", "mode", "cpu_topology"])
    out["harness_rev"] = rev or d.get("git_rev") or ""
    out["lscpu"] = {f["field"].rstrip(":"): f["data"] for f in (d.get("lscpu") or {}).get("lscpu", [])
                    if f.get("field") in LSCPU_FIELDS}
    out["docker_info"] = pick(d.get("docker_info") or {}, DOCKER_INFO_KEYS)
    for k in ("image", "oha_image", "helper_image"):
        out[k] = pick(d.get(k) or {}, ["id", "repo_digests"])
    # "node /nix/store/<hash>-nodejs-24.22.3/bin/node v24.22.3" -> "node v24.22.3"
    out["runtimes"] = [" ".join(w for w in line.split() if not w.startswith("/"))
                       for line in (d.get("runtimes") or "").splitlines() if line.strip()]
    return out


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1) + "\n" if not isinstance(data, str) else data)


def export_levels(src, out):
    """<tier>/<variant>/r<rep>/{server,oha}-c*.json and identity.json, then the run-level files."""
    n = 0
    for f in sorted(src.glob("*/*/r*/*")):
        rel = f.relative_to(src)
        if LEVEL_FILE.match(f.name) or f.name == "identity.json":
            d = json.loads(f.read_text())
            proj = server(d) if f.name.startswith("server-") else (
                pick(d, OHA_KEYS) if f.name.startswith("oha-") else identity(d))
            write(out / rel, proj)
            n += 1
    if (src / "runs.jsonl").exists():
        lines = [json.dumps(pick(json.loads(line), RUN_KEYS))
                 for line in (src / "runs.jsonl").read_text().splitlines() if line.strip()]
        write(out / "runs.jsonl", "\n".join(lines) + "\n")
    if (src / "order.json").exists():
        write(out / "order.json", pick(json.loads((src / "order.json").read_text()), ORDER_KEYS))
    for f in sorted((src / "vcpu-probe").glob("*.json")):
        write(out / "vcpu-probe" / f.name, pick(json.loads(f.read_text()), PROBE_KEYS))
    return n


def cwv_report(text):
    lines, error = [], False
    for line in text.splitlines():
        if CWV_LINE.match(line):
            lines.append(line)
        elif CWV_ERROR.search(line) and not error and "/" not in line.split(": ", 1)[0]:
            lines.append(line)
            error = True
    return "\n".join(lines) + "\n"


def export_cwv(src, out):
    """<tier>/<variant>/{cwv-c*.md, oha-c*.json, levels.jsonl, identity.json} and the watchdog list."""
    n = 0
    for f in sorted(src.glob("*/*/*")):
        rel = f.relative_to(src)
        if f.name.startswith("cwv-c") and f.suffix == ".md":
            write(out / rel, cwv_report(f.read_text()))
        elif f.name.startswith("oha-c") and f.suffix == ".json":
            write(out / rel, pick(json.loads(f.read_text()), OHA_KEYS))
        elif f.name == "identity.json":
            write(out / rel, identity(json.loads(f.read_text())))
        elif f.name == "levels.jsonl":
            lines = [json.dumps(pick(json.loads(line), CWV_LEVEL_KEYS))
                     for line in f.read_text().splitlines() if line.strip()]
            write(out / rel, "\n".join(lines) + "\n")
        else:
            continue
        n += 1
    if (src / WATCHDOG).exists():
        # tier, variant, level, killed_at, seconds_after_level_start: no host data. The header says what
        # report.py reads from it: the first stop (beyond 15 minutes) was by hand, before the watchdog.
        rows = [line for line in (src / WATCHDOG).read_text().splitlines() if line and not line.startswith("#")]
        write(out / WATCHDOG, "\n".join([
            "# browser levels whose bench.ts was ended, from the run log: by the 12-minute watchdog, or, when",
            "# seconds_after_level_start exceeds 900, by hand before the watchdog existed",
            "# tier\tvariant\tlevel\tkilled_at\tseconds_after_level_start"] + rows) + "\n")
    return n


def scan(root, extra=()):
    deny = DENY + [(re.compile(p), "denied by --deny") for p in extra]
    """["<path relative to root>:<line>: <rule>"]; never the matched text, so a hit cannot leak into logs."""
    problems = []
    for f in sorted(p for p in root.rglob("*") if p.is_file() or p.is_symlink()):
        rel = f.relative_to(root)
        if f.is_symlink():
            problems.append(f"{rel}: symlink")
            continue
        text = f.read_text(errors="replace")
        for pattern, what in deny:
            m = pattern.search(text)
            if m:
                problems.append(f"{rel}:{text.count(chr(10), 0, m.start()) + 1}: {what}")
    return problems


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("src", help="the raw timed run, results/timing-<date>")
    p.add_argument("out", help="where the public copy goes (replaced)")
    p.add_argument("--rev", default="", help="harness revision the run used (meta.json has none)")
    p.add_argument("--only", default=",".join(LEVEL_DIRS), help="level directories to export")
    p.add_argument("--deny", action="append", default=[], help="another regex the copy must not contain")
    a = p.parse_args(argv)
    if not all(a.deny):
        sys.exit("export: an empty --deny pattern would match everything")
    src, out = Path(a.src), Path(a.out)
    # Build beside out and move it in only when the scan is clean: a rejected copy never sits at out.
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=".export-", dir=out.parent))
    try:
        for name in a.only.split(","):
            if (src / name).is_dir():
                n = (export_cwv if name == "cwv" else export_levels)(src / name, tmp / name)
                print(f"export: {name}: {n} files")
        if (src / "matrix" / "meta.json").exists():
            write(tmp / "matrix" / "meta.json", meta(json.loads((src / "matrix" / "meta.json").read_text()), a.rev))
        problems = scan(tmp, a.deny)
        if problems:
            more = f"\n... and {len(problems) - 50} more" if len(problems) > 50 else ""
            sys.exit("export: denied content, nothing written\n" + "\n".join(problems[:50]) + more)
        if out.exists():
            shutil.rmtree(out)
        tmp.rename(out)
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)
    print(f"export: {out}: scan clean")


if __name__ == "__main__":
    main(sys.argv[1:])
