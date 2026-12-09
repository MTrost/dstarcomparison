#!/usr/bin/env python3
"""Summarize server ramps: median and min-max over repetitions per tier x variant x connections.

Reads bench/ramp.sh output (<root>/<tier>/<variant>/r<rep>/server-c<conns>.json) and the letter's
flat results (server-<store>-c<conns>.json, as the single-repetition tier "1vcpu-letter"), and
writes summary.csv and summary.md. It reports numbers and flags only, no ranking.

Every row carries its page cache (on or off) and whether that is the store as shipped. Primary
configurations (variants <store>-cache-on and -cache-off, PAGE_CACHE set) are tabulated apart from
the extras (as shipped: two workers, remix-bun-native) and from the letter's runs (as shipped).

    python3 bench/summary.py results/matrix-<date> [results/vm-20261207 ...] [--out DIR]
"""
import argparse
import csv
import json
import re
import statistics
import sys
from pathlib import Path

LETTER_TIER = "1vcpu-letter"
# (key, header, decimals)
METRICS = [
    ("rps", "rps", 0),
    ("p50_ms", "p50 ms", 2),
    ("p95_ms", "p95 ms", 2),
    ("p99_ms", "p99 ms", 2),
    ("error_pct", "errors %", 2),
    ("app_busy_cores", "app busy cores", 3),
    ("rps_per_busy_core", "rps per busy core", 0),
    ("load_busy_pct", "load-gen busy %", 1),
    ("rss_peak_mb", "RSS peak MB", 0),
]
# The page cache as shipped (bench/ramp.sh): Datastar and Go cache, Remix renders every request.
SHIPPED_CACHE = {"go": "on", "tuned": "on", "tuned-node": "on"}
PRIMARY = re.compile(r"-cache-(on|off)$")
FLAT = re.compile(r"^server-(?P<variant>.+)-c(?P<conns>\d+)\.json$")
NESTED = re.compile(r"^server-c(?P<conns>\d+)\.json$")
REP = re.compile(r"^r(?P<rep>\d+)$")


def records(root):
    """Yield (tier, variant, rep, conns, result) for every server result under root."""
    root = Path(root)
    for path in sorted(root.rglob("server-*.json")):
        rel = path.relative_to(root).parts
        flat, nested = FLAT.match(path.name), NESTED.match(path.name)
        if nested and len(rel) >= 4 and REP.match(rel[-2]):
            tier, variant, rep, conns = rel[-4], rel[-3], int(REP.match(rel[-2])["rep"]), int(nested["conns"])
        elif flat and len(rel) == 1:
            tier, variant, rep, conns = LETTER_TIER, flat["variant"], 1, int(flat["conns"])
        else:
            continue
        result = json.loads(path.read_text())
        # The letter's files (and runs before the page-cache knob) have no cache fields: as shipped.
        primary = PRIMARY.search(variant)
        store = PRIMARY.sub("", variant).removesuffix("-w2")
        result.setdefault("cache", primary[1] if primary else SHIPPED_CACHE.get(store, "off"))
        result.setdefault("as_shipped", result["cache"] == SHIPPED_CACHE.get(store, "off"))
        # The letter's files call the app vCPU's busy time cpu_cores.
        result.setdefault("app_busy_cores", result.get("cpu_cores"))
        rps, cores = result.get("rps"), result.get("app_busy_cores")
        result["rps_per_busy_core"] = rps / cores if rps is not None and cores else None
        yield tier, variant, rep, conns, result


def failures(root):
    path = Path(root) / "runs.jsonl"
    if not path.exists():
        return []
    runs = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    return [r for r in runs if r.get("status") != "ok"]


def summarize(roots):
    groups = {}
    for root in roots:
        for tier, variant, rep, conns, result in records(root):
            groups.setdefault((tier, variant, conns), []).append((rep, result))
    rows = []
    for (tier, variant, conns), reps in sorted(groups.items()):
        first = reps[0][1]
        kind = "letter" if tier == LETTER_TIER else "primary" if PRIMARY.search(variant) else "extra"
        row = {"tier": tier, "variant": variant, "kind": kind, "cache": first["cache"],
               "as_shipped": first["as_shipped"], "conns": conns, "reps": len(reps)}
        for key, _, _ in METRICS:
            values = [r[key] for _, r in reps if r.get(key) is not None]
            row[key] = (statistics.median(values), min(values), max(values)) if values else None
        flags = {}
        for rep, r in sorted(reps, key=lambda x: x[0]):
            for flag in r.get("flags", []):
                flags.setdefault(flag, []).append(f"r{rep}")
        row["flags"] = "; ".join(f"{f} ({', '.join(rs)})" for f, rs in sorted(flags.items()))
        rows.append(row)
    return rows


def fmt(value, decimals):
    return f"{value:,.{decimals}f}" if decimals else f"{round(value):,}"


def cell(stat, decimals, reps):
    if stat is None:
        return ""
    med, lo, hi = stat
    if reps == 1 or lo == hi:
        return fmt(med, decimals)
    return f"{fmt(med, decimals)} ({fmt(lo, decimals)}–{fmt(hi, decimals)})"


def write_csv(rows, path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tier", "variant", "kind", "cache", "as_shipped", "conns", "reps"]
                   + [f"{k}_{s}" for k, _, _ in METRICS for s in ("median", "min", "max")] + ["flags"])
        for row in rows:
            stats = []
            for key, _, decimals in METRICS:
                stat = row[key]
                stats += [round(v, max(decimals, 2)) for v in stat] if stat else ["", "", ""]
            w.writerow([row["tier"], row["variant"], row["kind"], row["cache"], str(row["as_shipped"]).lower(),
                        row["conns"], row["reps"]] + stats + [row["flags"]])


def write_md(rows, failed, path):
    lines = ["# Server ramp summary", "",
             "Median over repetitions, (min–max) when they differ. App busy cores: busy time of the store's",
             "vCPUs (user+nice+system+irq+softirq, summed over the vCPUs); the letter's tier reports its",
             "cpu_cores. Flags name the repetitions they occurred in. Cache: the store's page cache in",
             "that run; as shipped: whether that is the store's default.", ""]
    header = ["variant", "cache", "as shipped", "conns", "reps"] + [h for _, h, _ in METRICS] + ["flags"]
    titles = {"primary": "Primary (page cache on and off, one worker)", "extra": "Extras (as shipped)",
              "letter": "The letter (as shipped)"}
    for kind in ("primary", "extra", "letter"):
        for tier in sorted({r["tier"] for r in rows if r["kind"] == kind}):
            lines += [f"## {titles[kind]}: {tier}", "", "| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
            for row in (r for r in rows if r["kind"] == kind and r["tier"] == tier):
                cells = [row["variant"], row["cache"], "yes" if row["as_shipped"] else "no",
                         str(row["conns"]), str(row["reps"])]
                cells += [cell(row[k], d, row["reps"]) for k, _, d in METRICS] + [row["flags"]]
                lines.append("| " + " | ".join(cells) + " |")
            lines.append("")
    if failed:
        lines += ["## Failed runs", ""]
        lines += [f"- {json.dumps(f, sort_keys=True)}" for f in failed]
        lines.append("")
    Path(path).write_text("\n".join(lines))


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("roots", nargs="+", help="result directories (matrix output or the letter's flat files)")
    p.add_argument("--out", help="where to write summary.csv and summary.md (default: the first root)")
    args = p.parse_args(argv)
    rows = summarize(args.roots)
    if not rows:
        sys.exit("summary: no server results found")
    out = Path(args.out or args.roots[0])
    out.mkdir(parents=True, exist_ok=True)
    write_csv(rows, out / "summary.csv")
    write_md(rows, [f for root in args.roots for f in failures(root)], out / "summary.md")
    print(f"summary: {len(rows)} rows -> {out / 'summary.csv'}, {out / 'summary.md'}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1:])
