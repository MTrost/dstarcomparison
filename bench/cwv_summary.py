#!/usr/bin/env python3
"""Tabulate Core Web Vitals reports per tier x variant x load level.

Reads bench/cwv.sh output (<root>/cwv/<tier>/<variant>/cwv-c<level>.md plus levels.jsonl) and the
letter's flat reports (cwv-<variant>-c<level>.md, as the tier "1vcpu-letter"), parses the
Markdown tables bench.ts prints and writes summary-cwv.csv (one row per value) and summary-cwv.md.
Both of bench.ts's sites point at the same store, so every value has a Datastar and a Remix 3
column of the same store; the Markdown shows them as "Datastar / Remix 3". Numbers only, no
ranking. Browser runs measure the stores as shipped (bench/cwv.sh refuses PAGE_CACHE): every row
carries the store's page cache (on or off) and as_shipped, from levels.jsonl or, for the letter's
reports, the store's default.

    python3 bench/cwv_summary.py results/matrix-<date> [results/cwv-load-20261207 ...] [--out DIR]
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

LETTER_TIER = "1vcpu-letter"
# The page cache as shipped (bench/ramp.sh): Datastar and Go cache, Remix renders every request.
SHIPPED_CACHE = {"go": "on", "tuned": "on", "tuned-node": "on"}
FLAT = re.compile(r"^cwv-(?P<variant>.+)-c(?P<level>\d+)\.md$")
NESTED = re.compile(r"^cwv-c(?P<level>\d+)\.md$")
ERROR = re.compile(r"^[A-Za-z]+\.[A-Za-z]+: |Error: ")
MS = re.compile(r"^(-?[\d.]+)ms$")
SECTIONS = {"Desktop Cold": "desktop_cold", "Desktop Warm": "desktop_warm", "Mobile": "mobile",
            "Interactive INP": "inp"}
# Markdown tables: (title, section, metric, routes or devices)
ROUTES = ["Home", "Collection", "Category", "Subcategory", "Product"]
MOBILE_ROUTES = ["Home", "Category", "Product"]
DEVICES = ["Desktop", "Mobile (4x CPU)"]
TABLES = [
    ("Desktop cold TTFB (ms)", "desktop_cold", "ttfb_ms", ROUTES),
    ("Desktop cold LCP (ms)", "desktop_cold", "lcp_ms", ROUTES),
    ("Desktop warm LCP (ms)", "desktop_warm", "lcp_ms", ROUTES),
    ("Mobile LCP (ms)", "mobile", "lcp_ms", MOBILE_ROUTES),
    ("Mobile TBT (ms)", "mobile", "tbt_ms", MOBILE_ROUTES),
    ("INP worst (ms)", "inp", "max_ms", DEVICES),
    ("INP median (ms)", "inp", "median_ms", DEVICES),
    ("CLS, desktop cold", "desktop_cold", "cls", ROUTES),
    ("CLS, mobile", "mobile", "cls", MOBILE_ROUTES),
]


def ms(text):
    m = MS.match(text.strip())
    if not m:
        raise ValueError(f"not a duration: {text!r}")
    return float(m.group(1))


def pair(text, convert=float):
    a, b = text.split("/")
    return convert(a.strip()), convert(b.strip())


def parse_report(text):
    """{(section, route, metric): (datastar, remix)} from bench.ts's Markdown output."""
    values, section = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            section = next((key for prefix, key in SECTIONS.items() if line[3:].startswith(prefix)), None)
            continue
        if not section or not line.startswith("| ") or line.startswith("| :") or line.startswith(("| Route", "| Device")):
            continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        route = c[0]

        def put(metric, a, b):
            values[(section, route, metric)] = (a, b)

        if section == "desktop_cold":
            (ta, la), (tb, lb) = pair(c[1], ms), pair(c[2], ms)
            put("ttfb_ms", ta, tb)
            put("lcp_ms", la, lb)
            put("lcp_minus_ttfb_ms", ms(c[3]), ms(c[4]))
            put("js_kb", float(c[5]), float(c[6]))
            put("cls", *pair(c[7]))
        elif section == "desktop_warm":
            put("lcp_ms", ms(c[1]), ms(c[2]))
        elif section == "mobile":
            la, da = re.match(r"(\S+) \((\S+)\)", c[1]).groups()
            lb, db = re.match(r"(\S+) \((\S+)\)", c[2]).groups()
            put("lcp_ms", ms(la), ms(lb))
            put("lcp_minus_ttfb_ms", ms(da), ms(db))
            put("tbt_ms", *pair(c[3], ms))
            put("cls", *pair(c[4]))
        elif section == "inp":
            (xa, ma), (xb, mb) = pair(c[1], ms), pair(c[2], ms)
            put("max_ms", xa, xb)
            put("median_ms", ma, mb)
    return values


def load_levels(path):
    """levels.jsonl written by bench/cwv.sh: {level: record}."""
    if not path.exists():
        return {}
    records = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    return {r["level"]: r for r in records}


def cache_of(variant, record):
    """(cache, as_shipped) from a levels.jsonl record, else the store's default (as shipped)."""
    shipped = SHIPPED_CACHE.get(variant.removesuffix("-w2"), "off")
    return record.get("cache", shipped), record.get("as_shipped", True)


def runs(root):
    """Yield {tier, variant, cache, as_shipped, level, status, detail, flags, values} for every report
    under root."""
    root = Path(root)
    seen = set()
    for path in sorted(root.rglob("cwv-*.md")):
        rel = path.relative_to(root).parts
        flat, nested = FLAT.match(path.name), NESTED.match(path.name)
        if nested and len(rel) >= 3:
            tier, variant, level = rel[-3], rel[-2], int(nested["level"])
            levels = load_levels(path.parent / "levels.jsonl")
        elif flat and len(rel) == 1:
            tier, variant, level, levels = LETTER_TIER, flat["variant"], int(flat["level"]), {}
        else:
            continue
        seen.add((path.parent, tier, variant, level))
        text = path.read_text()
        values = parse_report(text)
        record = levels.get(level, {})
        if record:
            status = record["status"]
        else:  # the letter's files: bench.ts's report or its error
            status = "ok" if any(k[0] == "desktop_cold" for k in values) else "failed"
        detail = ""
        if status != "ok":
            detail = record.get("error") or next((l.strip() for l in text.splitlines() if ERROR.search(l)), "no report")
        cache, as_shipped = cache_of(variant, record)
        yield {"tier": tier, "variant": variant, "cache": cache, "as_shipped": as_shipped, "level": level,
               "status": status, "detail": detail, "flags": record.get("flags", []), "values": values}
    # Levels bench/cwv.sh did not run (after a failure) have no report, only a line in levels.jsonl.
    for path in sorted(root.rglob("levels.jsonl")):
        for level, r in load_levels(path).items():
            if r["status"] == "not_run" and (path.parent, r["tier"], r["variant"], level) not in seen:
                cache, as_shipped = cache_of(r["variant"], r)
                yield {"tier": r["tier"], "variant": r["variant"], "cache": cache, "as_shipped": as_shipped,
                       "level": level, "status": "not_run", "detail": r.get("reason", ""), "flags": [], "values": {}}


def fmt(v):
    return f"{v:g}"


def write_csv(rows, path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tier", "variant", "cache", "as_shipped", "level", "status", "section", "route", "metric",
                    "datastar", "remix"])
        for r in rows:
            head = [r["tier"], r["variant"], r["cache"], str(r["as_shipped"]).lower(), r["level"], r["status"]]
            if not r["values"]:
                w.writerow(head + ["", "", "", "", ""])
            for (section, route, metric), (a, b) in sorted(r["values"].items()):
                w.writerow(head + [section, route, metric, fmt(a), fmt(b)])


def write_md(rows, path):
    lines = ["# Core Web Vitals summary", "",
             "bench.ts (remix-run/remix demos/starmaster/scripts/bench.ts) with both sites on the same store,",
             "at each load level (oha connections; 0 = idle). Cells: the Datastar / Remix 3 column of bench.ts,",
             "both measuring that one store. Empty: no report at that level (see Levels). Every store runs",
             "as shipped; cache is its page cache.", ""]
    for tier in sorted({r["tier"] for r in rows}):
        tr = [r for r in rows if r["tier"] == tier]
        lines += [f"## {tier}", "", "### Levels", "", "| variant | cache | as shipped | level | status | detail | flags |",
                  "|---|---|---|---|---|---|---|"]
        for r in tr:
            lines.append(f"| {r['variant']} | {r['cache']} | {'yes' if r['as_shipped'] else 'no'} | {r['level']} | {r['status']} "
                         f"| {r['detail'].replace('|', '/')} | {', '.join(r['flags'])} |")
        lines.append("")
        for title, section, metric, cols in TABLES:
            body = []
            for r in tr:
                if r["status"] == "not_run":
                    continue
                cells = []
                for col in cols:
                    v = r["values"].get((section, col, metric))
                    cells.append(f"{fmt(v[0])} / {fmt(v[1])}" if v else "")
                if any(cells):
                    body.append(f"| {r['variant']} | {r['level']} | " + " | ".join(cells) + " |")
            if body:
                lines += [f"### {title}", "", "| variant | level | " + " | ".join(cols) + " |",
                          "|---|---|" + "---|" * len(cols)] + body + [""]
    Path(path).write_text("\n".join(lines))


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("roots", nargs="+", help="result directories (bench/cwv.sh output or the letter's flat reports)")
    p.add_argument("--out", help="where to write summary-cwv.csv and summary-cwv.md (default: the first root)")
    args = p.parse_args(argv)
    rows = sorted((r for root in args.roots for r in runs(root)),
                  key=lambda r: (r["tier"], r["variant"], r["level"]))
    if not rows:
        sys.exit("cwv_summary: no reports found")
    out = Path(args.out or args.roots[0])
    out.mkdir(parents=True, exist_ok=True)
    write_csv(rows, out / "summary-cwv.csv")
    write_md(rows, out / "summary-cwv.md")
    print(f"cwv_summary: {len(rows)} runs -> {out / 'summary-cwv.csv'}, {out / 'summary-cwv.md'}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1:])
