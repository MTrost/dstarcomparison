#!/usr/bin/env python3
"""Paired report of a timed run: validity first, then per-configuration numbers and paired ratios.

Reads <root>/matrix (bench/matrix.sh: <tier>/<variant>/r<rep>/server-c<conns>.json with oha-c*.json,
runs.jsonl, order.json, vcpu-probe/), and when present <root>/cwv (bench/cwv.sh) and
<root>/fullramp/<tier>/<variant>/r1 (bench/ramp.sh, one repetition), and writes <root>/report.md.
It states numbers and ratios, never rankings.

Validity rule, per level of one repetition: "capped" (excluded from every number below) when its
flags hold loadgen_saturated, oha_failed or store_changed; "noisy" (kept, marked) when they hold
steal (app or load-generator vCPUs > 2 % steal). Paired ratios pair repetitions by number: the
matrix runs every configuration once per repetition, in a shuffled order.

    python3 bench/report.py results/timing-<date> [--out FILE]
"""
import argparse
import json
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cwv_summary  # noqa: E402  (bench.ts's Markdown parser)

STORES = ["go", "tuned", "tuned-node", "remix", "remix-bun"]
SHIPPED_CACHE = {"go": "on", "tuned": "on", "tuned-node": "on", "remix": "off", "remix-bun": "off"}
TIERS = ["1vcpu", "2vcpu"]
FLAGS = ["loadgen_saturated", "steal", "store_changed", "procs_changed", "oha_failed"]
CAPPING = {"loadgen_saturated", "oha_failed", "store_changed"}
FD_ERROR = "Too many open files"
REP = re.compile(r"^r(\d+)$")
SERVER = re.compile(r"^server-c(\d+)\.json$")
NOISY, CAPPED = "†", "‡"


# ---------- loading ----------

def parse_variant(variant):
    m = re.match(r"^(?P<store>.+?)(?:-w(?P<w>\d+))?(?:-cache-(?P<cache>on|off))?$", variant)
    store, workers = m["store"], int(m["w"] or 1)
    cache = m["cache"] or SHIPPED_CACHE.get(store, "off")
    return {"store": store, "workers": workers, "cache": cache,
            "kind": "primary" if m["cache"] else "extra", "as_shipped": cache == SHIPPED_CACHE.get(store, "off")}


def config_order(cid):
    tier, variant = cid.split("/", 1)
    meta = parse_variant(variant)
    store = STORES.index(meta["store"]) if meta["store"] in STORES else len(STORES)
    return (TIERS.index(tier) if tier in TIERS else 9, meta["workers"], store, meta["cache"] != "on", variant)


def fd_errors(oha):
    return sum(v for k, v in (oha.get("errorDistribution") or {}).items() if FD_ERROR in k)


def error_pct_without_fd(oha):
    """ramp.sh's error_pct with oha's own "Too many open files" errors left out (client side)."""
    codes = oha.get("statusCodeDistribution") or {}
    ok = sum(v for k, v in codes.items() if k.startswith("2"))
    bad = sum(v for k, v in (oha.get("errorDistribution") or {}).items() if "deadline" not in k)
    bad += sum(v for k, v in codes.items() if not k.startswith("2")) - fd_errors(oha)
    return 100 * bad / (ok + bad) if ok + bad else 100.0


def load_levels(base):
    """{"<tier>/<variant>": {rep: {conns: record}}} with each record's validity marks."""
    data = {}
    if not base.is_dir():
        return data
    for path in sorted(base.glob("*/*/r*/server-c*.json")):
        tier, variant, rep_dir = path.parts[-4:-1]
        if not REP.match(rep_dir):
            continue
        rec = json.loads(path.read_text())
        flags = set(rec.get("flags") or [])
        rec["capped"] = bool(flags & CAPPING) or rec.get("rps") is None
        rec["noisy"] = "steal" in flags
        oha_path = path.with_name(path.name.replace("server-", "oha-"))
        oha = json.loads(oha_path.read_text()) if oha_path.exists() else {}
        rec["fd_errors"] = fd_errors(oha) if oha.get("summary") else None
        rec["error_pct_no_fd"] = error_pct_without_fd(oha) if oha.get("summary") else None
        conns = int(SERVER.match(path.name)[1])
        data.setdefault(f"{tier}/{variant}", {}).setdefault(int(REP.match(rep_dir)[1]), {})[conns] = rec
    return data


def read_jsonl(path):
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()] if path.exists() else []


# ---------- statistics and cells ----------

def stat(values):
    values = [v for v in values if v is not None]
    return (statistics.median(values), min(values), max(values)) if values else None


def num(v, d=0):
    return f"{v:,.{d}f}"


def spread(values, d=0, unit=""):
    s = stat(values)
    if s is None:
        return "—"
    med, lo, hi = s
    if len(values) == 1 or num(lo, d) == num(hi, d):
        return f"{num(med, d)}{unit}"
    return f"{num(med, d)}{unit} ({num(lo, d)}–{num(hi, d)})"


def marks(noisy, capped):
    return (f" {NOISY}{noisy}" if noisy else "") + (f" {CAPPED}{capped}" if capped else "")


class Run:
    def __init__(self, root):
        self.root = Path(root)
        mdir = self.root / "matrix"
        self.levels = load_levels(mdir)
        order = json.loads((mdir / "order.json").read_text()) if (mdir / "order.json").exists() else {}
        self.planned_reps = len(order.get("reps", [])) or None
        self.configs = {}
        for c in order.get("configs", []):
            self.configs[c["id"]] = dict(c)
        for cid in self.levels:
            self.configs.setdefault(cid, {"id": cid, "tier": cid.split("/")[0], **parse_variant(cid.split("/", 1)[1])})
        for c in self.configs.values():
            c.setdefault("variant", c["id"].split("/", 1)[1])
        self.ids = sorted(self.configs, key=config_order)
        self.runs = read_jsonl(mdir / "runs.jsonl")
        # Only repetitions whose run finished ok count; one still running has no line yet.
        self.excluded = {}
        if self.runs:
            status = {(r.get("id"), r.get("rep")): r.get("status") for r in self.runs}
            for cid, reps in self.levels.items():
                for rep in sorted(reps):
                    if status.get((cid, rep)) != "ok":
                        why = status.get((cid, rep)) or "no line in runs.jsonl (still running?)"
                        self.excluded.setdefault(cid, []).append(f"r{rep}: {why}")
                        del reps[rep]
        self.probes = {p.stem: json.loads(p.read_text()) for p in sorted((mdir / "vcpu-probe").glob("*.json"))}

    def reps(self, cid):
        return sorted(self.levels.get(cid, {}))

    def level(self, cid, rep, conns):
        return self.levels.get(cid, {}).get(rep, {}).get(conns)

    def best(self, cid, rep):
        """The repetition's level with the most rps among the levels that are not capped."""
        recs = [(c, r) for c, r in self.levels.get(cid, {}).get(rep, {}).items() if not r["capped"]]
        return max(recs, key=lambda cr: cr[1]["rps"]) if recs else (None, None)

    def sample(self, cid, rep, what):
        """(value, noisy) for one repetition, "capped", or None when the data is missing.

        what: "peak" (rps at the best level), "peak_per_core", "rss" (peak over all levels),
        or (field, conns)."""
        if what == "rss":
            recs = self.levels.get(cid, {}).get(rep)
            vals = [r.get("rss_peak_mb") for r in (recs or {}).values() if r.get("rss_peak_mb") is not None]
            return (max(vals), False) if vals else None
        if what in ("peak", "peak_per_core"):
            if rep not in self.levels.get(cid, {}):
                return None
            c, r = self.best(cid, rep)
            if r is None:
                return "capped"
            if what == "peak":
                return r["rps"], r["noisy"]
            cores = r.get("app_busy_cores")
            return (r["rps"] / cores, r["noisy"]) if cores else None
        field, conns = what
        r = self.level(cid, rep, conns)
        if r is None or r.get(field) is None:
            return None
        return "capped" if r["capped"] else (r[field], r["noisy"])

    def cell(self, cid, what, d=0):
        got = [self.sample(cid, rep, what) for rep in self.reps(cid)]
        vals = [g for g in got if isinstance(g, tuple)]
        if not vals and not got.count("capped"):
            return "—"
        return spread([v for v, _ in vals], d) + marks(sum(n for _, n in vals), got.count("capped"))

    def ratio(self, a, b, what):
        """B/A per repetition present in both: (cell text, number of pairs)."""
        ratios, noisy, capped = [], 0, 0
        for rep in sorted(set(self.reps(a)) & set(self.reps(b))):
            sa, sb = self.sample(a, rep, what), self.sample(b, rep, what)
            if sa is None or sb is None:
                continue
            if "capped" in (sa, sb):
                capped += 1
                continue
            if sa[0]:
                ratios.append(sb[0] / sa[0])
                noisy += sa[1] or sb[1]
        if not ratios:
            return ("—" + marks(0, capped)) if capped else "—", 0
        return spread(ratios, 2) + marks(noisy, capped), len(ratios)


# ---------- sections ----------

def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    return out + ["| " + " | ".join(str(c) for c in row) + " |" for row in rows] + [""]


def pct(k, n):
    return f"{100 * k / n:.0f}%" if n else "—"


def validity(run):
    lines = ["## 1. Run validity", "",
             f"Rule, per level of one repetition: **capped** ({CAPPED}) = flags hold loadgen_saturated, oha_failed "
             f"or store_changed; such levels are left out of every number below and counted where they would "
             f"have been. **Noisy** ({NOISY}) = flag steal (app or load-generator vCPUs > 2 % steal time); kept "
             f"and counted. In later tables {NOISY}n / {CAPPED}n after a cell = how many repetitions (or pairs) "
             f"behind it were noisy / capped.", ""]
    # Repetitions and failed runs.
    ok = Counter(r["id"] for r in run.runs if r.get("status") == "ok")
    failed = [r for r in run.runs if r.get("status") != "ok"]
    planned = run.planned_reps
    lines += ["### Repetitions", "",
              f"{len(run.runs)} runs in runs.jsonl, {len(failed)} failed; "
              f"{'planned: ' + str(planned) + ' repetitions per configuration' if planned else 'no order.json'}.", ""]
    rows = []
    for cid in run.ids:
        c = run.configs[cid]
        rows.append([cid, c.get("kind", ""), c.get("cache", ""), "yes" if c.get("as_shipped") else "no",
                     ok.get(cid, 0), len(run.reps(cid)), ", ".join(f"r{r}" for r in run.reps(cid))])
        rows[-1].append("; ".join(run.excluded.get(cid, [])))
    lines += table(["config", "kind", "cache", "as shipped", "ok runs", "reps used", "reps", "left out"], rows)
    if failed:
        lines += ["Failed runs:", ""]
        lines += [f"- `{r.get('id')}` r{r.get('rep')}: status {r.get('status')}, exit {r.get('exit')}" for r in failed]
        lines.append("")
    # Flag shares.
    lines += ["### Flags per configuration", "",
              "Share of all levels (every repetition × connection level) carrying each flag; capped and noisy "
              "per the rule above. fd-limited: oha reported \"Too many open files\" (its own file-descriptor "
              "limit, client side) at that level.", ""]
    rows = []
    for cid in run.ids:
        recs = [r for rep in run.levels.get(cid, {}).values() for r in rep.values()]
        n = len(recs)
        has = lambda f: sum(f in (r.get("flags") or []) for r in recs)  # noqa: E731
        rows.append([cid, n, pct(sum(r["capped"] for r in recs), n), pct(sum(r["noisy"] for r in recs), n)]
                    + [pct(has(f), n) for f in FLAGS] + [pct(sum(bool(r.get("fd_errors")) for r in recs), n)])
    lines += table(["config", "levels", "capped", "noisy"] + FLAGS + ["fd-limited"], rows)
    # Magnitudes.
    top = sorted({c for d in run.levels.values() for rep in d.values() for c in rep})[-2:]
    lines += ["### Magnitudes", "",
              "Load-generator busy: max over levels of load_busy_pct (vCPUs 4-7). Steal: app_steal_pct over all "
              "levels, median and max; load-generator steal max. Errors at the top levels "
              f"({', '.join(map(str, top))} connections): error_pct as recorded, median (min–max) over "
              "repetitions, then without oha's own \"Too many open files\" errors, and the largest count of "
              "those per level.", ""]
    rows = []
    for cid in run.ids:
        recs = [r for rep in run.levels.get(cid, {}).values() for r in rep.values()]
        steal = [r.get("app_steal_pct") for r in recs if r.get("app_steal_pct") is not None]
        row = [cid, num(max((r.get("load_busy_pct") or 0) for r in recs), 1) if recs else "—",
               num(statistics.median(steal), 2) if steal else "—", num(max(steal), 2) if steal else "—",
               num(max((r.get("load_steal_pct") or 0) for r in recs), 2) if recs else "—"]
        for c in top:
            at = [run.level(cid, rep, c) for rep in run.reps(cid)]
            at = [r for r in at if r]
            row += [spread([r.get("error_pct") for r in at], 2), spread([r.get("error_pct_no_fd") for r in at], 2),
                    max((r.get("fd_errors") or 0 for r in at), default="—")]
        rows.append(row)
    header = ["config", "max load-gen busy %", "app steal % median", "app steal % max", "load steal % max"]
    for c in top:
        header += [f"errors % @{c}", f"errors % @{c} w/o fd", f"fd errors @{c}"]
    lines += table(header, rows)
    # Saturation of the app vCPUs.
    lines += ["### Were the app vCPUs saturated?", "",
              "app_busy_per_vcpu (1.0 = the vCPU busy the whole level) at the levels the headline numbers use: "
              "each repetition's best level, 256 and 1024 connections. Per vCPU, median over repetitions "
              "(capped levels left out).", ""]
    rows = []
    for cid in run.ids:
        def busy(recs):
            recs = [r for r in recs if r and not r["capped"] and r.get("app_busy_per_vcpu")]
            if not recs:
                return "—"
            per = zip(*[r["app_busy_per_vcpu"] for r in recs])
            return " / ".join(num(statistics.median(v), 2) for v in per)
        reps = run.reps(cid)
        rows.append([cid, busy([run.best(cid, rep)[1] for rep in reps]),
                     busy([run.level(cid, rep, 256) for rep in reps]), busy([run.level(cid, rep, 1024) for rep in reps])])
    lines += table(["config", "best level", "256", "1024"], rows)
    # vCPU probe.
    if run.probes:
        lines += ["### vCPU probe", "",
                  "bench/vcpu-probe.sh: usable capacity of the 2vcpu tier's vCPUs relative to one of them "
                  "(a CPU-bound loop), idle and with the load-generator vCPUs busy.", ""]
        rows = [[name, p.get("app_cpus", ""), p.get("idle", {}).get("ratio", "—"),
                 p.get("load_busy", {}).get("ratio", "—")] for name, p in run.probes.items()]
        lines += table(["probe", "app vCPUs", "ratio idle", "ratio load busy"], rows)
    return lines


def peak_levels(run, cid):
    levels = Counter(run.best(cid, rep)[0] for rep in run.reps(cid))
    levels.pop(None, None)
    return ", ".join(f"{c} (×{n})" if n > 1 else str(c) for c, n in sorted(levels.items(), key=lambda cn: (-cn[1], cn[0]))) or "—"


def headline(run):
    lines = ["## 2. Per configuration", "",
             "Median over repetitions (min–max). Peak: each repetition's best level (most rps among its "
             "levels that are not capped); the level column counts how often each level was the best. "
             "RSS: rss_peak_mb, the largest over all levels of a repetition. Errors: error_pct as recorded, "
             "then without oha's own \"Too many open files\" errors (w/o fd; see Caveats).", ""]
    rows = []
    for cid in run.ids:
        rows.append([cid, len(run.reps(cid)), run.cell(cid, "peak"), peak_levels(run, cid),
                     run.cell(cid, ("rps", 256)), run.cell(cid, ("rps", 1024)),
                     run.cell(cid, ("p99_ms", 256), 1), run.cell(cid, ("p99_ms", 1024), 1)]
                    + error_cells(run, cid) + [run.cell(cid, "rss")])
    lines += table(["config", "reps", "peak rps", "peak level", "rps @256", "rps @1024", "p99 ms @256",
                    "p99 ms @1024"] + ERROR_HEADER + ["RSS peak MB"], rows)
    return lines


ERROR_HEADER = ["errors % @1024", "w/o fd @1024", "errors % @2048", "w/o fd @2048"]


def error_cells(run, cid):
    return [run.cell(cid, (field, c), 2) for c in (1024, 2048) for field in ("error_pct", "error_pct_no_fd")]


RATIO_COLS = [("peak rps", "peak"), ("rps @256", ("rps", 256)), ("rps @1024", ("rps", 1024)),
              ("p99 @256", ("p99_ms", 256)), ("p99 @1024", ("p99_ms", 1024))]


def pairs(run):
    """[(effect, tier, a, b)] for every pair whose configurations exist."""
    out = []
    have = set(run.ids)
    add = lambda effect, tier, a, b: out.append((effect, tier, a, b)) if a in have and b in have else None  # noqa: E731
    for tier in TIERS:
        for a, b in (("remix", "remix-bun"), ("tuned", "tuned-node")):
            for cache in ("on", "off"):
                add("runtime", tier, f"{tier}/{a}-cache-{cache}", f"{tier}/{b}-cache-{cache}")
    for tier in TIERS:
        for s in STORES:
            add("cache", tier, f"{tier}/{s}-cache-off", f"{tier}/{s}-cache-on")
    for s in STORES:
        for cache in ("on", "off"):
            add("vcpus", "1vcpu → 2vcpu", f"1vcpu/{s}-cache-{cache}", f"2vcpu/{s}-cache-{cache}")
    for s in STORES:
        add("cluster", "2vcpu", f"2vcpu/{s}-cache-{SHIPPED_CACHE[s]}", f"2vcpu/{s}-w2")
    return out


def ratio_table(run, items, extra=()):
    rows = []
    for effect, tier, a, b in items:
        cells = [run.ratio(a, b, what) for _, what in list(RATIO_COLS) + list(extra)]
        rows.append([tier, a.split("/", 1)[1], b.split("/", 1)[1], max(n for _, n in cells)] + [c for c, _ in cells])
    return table(["tier", "A", "B", "pairs"] + [f"{h} B/A" for h, _ in list(RATIO_COLS) + list(extra)], rows)


def worker_split(run, cid, conns):
    """Per repetition: (sorted worker shares, primary share, helper share) of the store's CPU seconds."""
    out = []
    for rep in run.reps(cid):
        r = run.level(cid, rep, conns)
        procs = (r or {}).get("procs_cpu") or []
        total = sum(p.get("cpu_s") or 0 for p in procs)
        if not total:
            continue
        share = lambda role: [100 * (p.get("cpu_s") or 0) / total for p in procs if p.get("role") == role]  # noqa: E731
        out.append((sorted(share("worker"), reverse=True), sum(share("primary")), sum(share("helper"))))
    return out


def effects(run):
    all_pairs = pairs(run)
    by = lambda e: [p for p in all_pairs if p[0] == e]  # noqa: E731
    lines = ["## 3. Paired effects", "",
             "Each cell: B/A per repetition, pairing the two configurations' runs of the same repetition "
             "number; median (min–max) over the pairs present in both. Throughput ratios > 1 mean B served "
             "more requests per second; p99 ratios > 1 mean B's 99th-percentile latency was higher.", "",
             "### (a) Runtime: same app, same page cache, same tier", ""]
    lines += ratio_table(run, by("runtime"))
    lines += ["### (b) Page cache: on (B) vs off (A)", ""]
    lines += ratio_table(run, by("cache"))
    lines += ["### (c) 1 → 2 vCPUs: same app and page cache", "",
              "Scaling factor = 2vcpu / 1vcpu. rps per busy core: rps / app_busy_cores at each repetition's "
              "best level (medians per tier, then the paired ratio).", ""]
    lines += ratio_table(run, by("vcpus"))
    rows = []
    for _, _, a, b in by("vcpus"):
        rows.append([a.split("/", 1)[1], run.cell(a, "peak_per_core"), run.cell(b, "peak_per_core"),
                     run.ratio(a, b, "peak_per_core")[0]])
    lines += table(["config", "rps per busy core, 1vcpu", "rps per busy core, 2vcpu", "2vcpu / 1vcpu"], rows)
    lines += ["### (d) Cluster: two workers (B, as shipped) vs one process as shipped (A), 2vcpu", ""]
    lines += ratio_table(run, by("cluster"))
    lines += ["Worker CPU split: each process's share of the store's CPU seconds during the level "
              "(procs_cpu), median over repetitions; workers listed larger first. "
              "Flag: a worker below 30 % of the store's CPU in any repetition.", ""]
    rows = []
    for _, _, _, b in by("cluster"):
        for conns in (256, 1024):
            split = worker_split(run, b, conns)
            if not split:
                rows.append([b, conns, 0, "—", "—", "—", ""])
                continue
            n = max(len(w) for w, _, _ in split)
            workers = " / ".join(num(statistics.median(w[i] for w, _, _ in split if len(w) > i), 1) for i in range(n))
            low = min((min(w) for w, _, _ in split if w), default=None)
            rows.append([b, conns, len(split), workers, spread([p for _, p, _ in split], 1),
                         spread([h for _, _, h in split], 1),
                         f"a worker at {num(low, 1)} %" if low is not None and low < 30 else ""])
    lines += table(["config", "conns", "reps", "worker shares %", "primary %", "helpers %", "flag"], rows)
    lines += ["### (e) Tail latency and errors side by side", "",
              "The pairs above, each side's own median (min–max) over repetitions.", ""]
    rows = []
    for effect, tier, a, b in all_pairs:
        for side, cid in (("A", a), ("B", b)):
            rows.append([effect if side == "A" else "", tier if side == "A" else "", side, cid,
                         run.cell(cid, ("p99_ms", 256), 1), run.cell(cid, ("p99_ms", 1024), 1)]
                        + error_cells(run, cid))
    lines += table(["effect", "tier", "side", "config", "p99 ms @256", "p99 ms @1024"] + ERROR_HEADER, rows)
    lines += ["### (f) Memory", "",
              "rss_peak_mb, the largest over the levels of a repetition; median (min–max) over repetitions.", ""]
    cols = [(t, c) for t in TIERS for c in ("off", "on")]
    rows = []
    for s in STORES:
        row = [s] + [run.cell(f"{t}/{s}-cache-{c}", "rss") if f"{t}/{s}-cache-{c}" in run.configs else "—"
                     for t, c in cols]
        row.append(run.cell(f"2vcpu/{s}-w2", "rss") if f"2vcpu/{s}-w2" in run.configs else "—")
        rows.append(row)
    lines += table(["store"] + [f"{t} cache {c}" for t, c in cols] + ["2vcpu w2 (as shipped)"], rows)
    return lines


def browser(run):
    base = run.root / "cwv"
    if not base.is_dir():
        return []
    rows = sorted(cwv_summary.runs(base), key=lambda r: (config_order(f"{r['tier']}/{r['variant']}"), r["level"]))
    if not rows:
        return []
    lines = ["## 4. Browser (bench.ts, stores as shipped)", "",
             "bench.ts's two site columns both measure this one store; each value pools them. Desktop TTFB and "
             "LCP (cold): median over 5 routes × 2 columns; mobile LCP and TBT: median over 3 routes × 2 "
             "columns; INP: worst = max, median = median of the two columns' values, desktop / mobile; CLS: "
             "max over every route, column and device. Level = oha connections (0 = idle).", ""]

    def med(values, section, metric, routes, d=0):
        vals = [x for r in routes for x in values.get((section, r, metric), ())]
        return num(statistics.median(vals), d) if vals else "—"

    def inp(values, metric, fn):
        out = []
        for dev in cwv_summary.DEVICES:
            v = values.get(("inp", dev, metric))
            out.append(num(fn(v), 0) if v else "—")
        return " / ".join(out)

    # Levels whose bench.ts was ended: cwv/stopped-by-watchdog.tsv, written from the run log (tier, variant,
    # level, killed_at, seconds after the level started). The 12-minute watchdog ends a level 12-13 minutes
    # in; a level ended later than 15 minutes was ended by hand, before the watchdog existed. Their status
    # says so instead of the browser error the kill caused.
    stopped = {}
    wd = base / "stopped-by-watchdog.tsv"
    if wd.exists():
        for line in wd.read_text().splitlines():
            if line and not line.startswith("#"):
                tier, variant, level, _, seconds = line.split("\t")[:5]
                minutes = int(seconds) / 60
                stopped[(tier, variant, int(level))] = (
                    ("stopped (manual)", f"bench.ts had run {minutes:.1f} minutes and was ended by hand")
                    if minutes > 15 else
                    ("stopped (watchdog)", f"bench.ts had not finished after 12 minutes; ended at {minutes:.1f} minutes"))
    table_rows, first_failed = [], {}
    for r in rows:
        cid = f"{r['tier']}/{r['variant']}"
        if (r["tier"], r["variant"], r["level"]) in stopped:
            status, detail = stopped[(r["tier"], r["variant"], r["level"])]
            r = dict(r, status=status, detail=detail)
        if r["status"] != "ok":
            first_failed.setdefault(cid, (r["level"], r["status"], r["detail"]))
        v = r["values"]
        cls = [x for (s, _, m), pair in v.items() if m == "cls" for x in pair]
        table_rows.append([cid, r["level"], r["status"],
                           med(v, "desktop_cold", "ttfb_ms", cwv_summary.ROUTES, 1),
                           med(v, "desktop_cold", "lcp_ms", cwv_summary.ROUTES),
                           med(v, "mobile", "lcp_ms", cwv_summary.MOBILE_ROUTES),
                           med(v, "mobile", "tbt_ms", cwv_summary.MOBILE_ROUTES),
                           inp(v, "max_ms", max), inp(v, "median_ms", statistics.median),
                           f"{max(cls):g}" if cls else "—", ", ".join(r["flags"])])
    lines += table(["config", "level", "status", "desktop TTFB ms", "desktop LCP ms", "mobile LCP ms",
                    "mobile TBT ms", "INP worst ms", "INP median ms", "CLS max", "flags"], table_rows)
    lines += ["First level that did not complete:", ""]
    for cid in sorted({f"{r['tier']}/{r['variant']}" for r in rows}, key=config_order):
        f = first_failed.get(cid)
        lines.append(f"- `{cid}`: " + (f"{f[0]} ({f[1]}: {f[2]})" if f else "none (every level reported)"))
    return lines + [""]


def fullramp(run):
    data = load_levels(run.root / "fullramp")
    if not data:
        return []
    lines = ["## 5. Full ramp (one repetition)", "",
             f"rps, p99 ms and errors % at each level; {NOISY} noisy, {CAPPED} capped (left as recorded here).", ""]
    for cid in sorted(data, key=config_order):
        for rep, levels in sorted(data[cid].items()):
            conns = sorted(levels)
            mark = lambda r: (NOISY if r["noisy"] else "") + (CAPPED if r["capped"] else "")  # noqa: E731
            lines += [f"### {cid} r{rep}", ""]
            lines += table(["conns"] + [f"{c}{mark(levels[c])}" for c in conns],
                           [["rps"] + [num(levels[c]["rps"]) if levels[c].get("rps") is not None else "—" for c in conns],
                            ["p99 ms"] + [num(levels[c]["p99_ms"], 1) if levels[c].get("p99_ms") is not None else "—"
                                          for c in conns],
                            ["errors %"] + [num(levels[c]["error_pct"], 2) if levels[c].get("error_pct") is not None
                                            else "—" for c in conns]])
    return lines


def caveats(run):
    recs = [r for d in run.levels.values() for rep in d.values() for r in rep.values()]
    noisy = sum(r["noisy"] for r in recs)
    fd = [r for r in recs if r.get("fd_errors")]
    fd_levels = sorted({r["conns"] for r in fd})
    shipped = [cid for cid in run.ids if run.configs[cid].get("as_shipped")]
    app_cpus = sorted({f"{r.get('tier')}: {r.get('app_cpus')}" for r in run.runs if r.get("app_cpus")})
    lines = ["## 6. Caveats", "",
             "- **As shipped.** as_shipped marks the store's own default page cache: go, tuned and tuned-node "
             "with the cache on, remix and remix-bun with it off, and every two-worker extra (PAGE_CACHE unset). "
             f"As shipped here: {', '.join(f'`{c}`' for c in shipped) or 'none'}. Every other primary "
             "configuration changes the store's default.",
             "- **What the caches serve.** The Datastar cache (tuned, tuned-node) serves guests without a cart; "
             "Remix's cache serves only requests without a Cookie header; Go's as-shipped cache is a bounded LRU "
             "without TTL. oha sends no cookies, so with the cache on every measured request is eligible for a "
             "hit in every store; real traffic with sessions would hit less, differently per store.",
             f"- **Steal.** {noisy} of {len(recs)} levels ({pct(noisy, len(recs))}) carry the steal flag (> 2 % on "
             "the app or load-generator vCPUs). They are kept and marked; section 1 gives the magnitudes.",
             ]
    if fd:
        opened = sorted({r["conns"] - r["fd_errors"] for r in fd})
        lines.append(f"- **Load-generator file-descriptor limit.** oha reported \"Too many open files\" at "
                     f"{len(fd)} levels (connections {', '.join(map(str, fd_levels))}), up to "
                     f"{max(r['fd_errors'] for r in fd):,} per level; connections minus these errors: "
                     f"{', '.join(map(str, opened))}, consistent with one error per connection oha could not open. "
                     "These levels then ran with fewer open connections than their label, and error_pct counts "
                     "these client-side failures. "
                     "Sections 1-3 show error % with and without them (w/o fd). The validity rule above does "
                     "not cap these levels.")
    lines += [
        f"- **vCPU layout.** The letter ran the store on vCPU 0 and oha on vCPU 1 of its VM. Here: app vCPUs "
        f"{'; '.join(app_cpus) or '(runs.jsonl has none)'}, oha on vCPUs 4-7, harness and browser on 1,3. "
        "The guest reports vCPUs 0-1, 2-3, 4-5 and 6-7 as sharing L1/L2. All allocations are vCPUs; nothing "
        "here says which physical cores or SMT threads they ran on.",
        "- **Pairing.** Repetitions are paired by number; both runs of a pair belong to the same pass over the "
        "configurations but not to the same minute.",
        "- **Open-file limit (observed here).** Every store and oha container ran with nofile 65536 (recorded per "
        "process in identity.json). A first attempt ran with Docker's default soft limit of 1024: oha then failed "
        "with \"Too many open files\" above about 983 connections. Those runs were discarded and are not in "
        "this report; nor are the pilot runs or a full ramp cut off by the end of the run.",
        "- **Observed here vs. the letter's machine.** Everything above was measured on our VM. Whether the "
        "letter's runs hit the same 1024 open-file default, or the same steal, cannot be told from its "
        "published files; any statement about that is inference, not measurement.",
        "- **Stopped browser levels.** Section 4 tells apart: \"stopped (watchdog)\", a level that had not "
        "finished after 12 minutes and was ended by the watchdog; \"stopped (manual)\", a level ended by hand "
        "before the watchdog existed (cwv/stopped-by-watchdog.tsv gives the minutes); \"failed\", bench.ts's "
        "own error, such as its 30 s page timeout; and \"not_run\", the higher levels of a store after a "
        "level that did not complete, as in the letter.",
        ""]
    return lines


HEAD_TO_HEAD = (("Bun", "tuned", "remix-bun"), ("Node", "tuned-node", "remix"))


def at256(run, conns=256):
    """Fixed concurrency first: every app in every primary configuration, and Datastar against Remix on
    the same runtime, page cache and vCPU tier, all at the same number of connections."""
    lines = [f"## At {conns} connections", "",
             f"Every number in this section is measured at {conns} concurrent connections (oha, 15 s per "
             "repetition), median over repetitions (min–max); † / ‡ as in section 1 (noisy / capped). "
             "Tier = vCPUs given to the app (1vcpu: vCPU 0; 2vcpu: vCPUs 0,2).", ""]
    cols = [(tier, cache) for tier in TIERS for cache in ("off", "on")]
    head = ["app"] + [f"{tier} cache {cache}" for tier, cache in cols]
    for title, what, d in ((f"Requests per second at {conns} connections", ("rps", conns), 0),
                           (f"p99 latency (ms) at {conns} connections", ("p99_ms", conns), 1),
                           (f"Errors (%) at {conns} connections", ("error_pct", conns), 2)):
        rows = [[s] + [run.cell(f"{tier}/{s}-cache-{cache}", what, d) for tier, cache in cols] for s in STORES]
        lines += [f"### {title}", ""] + table(head, rows)
    lines += [f"### Datastar against Remix on the same runtime, page cache and tier, at {conns} connections", "",
              "Ratio = Datastar / Remix per repetition (paired by repetition number), median (min–max). "
              "rps ratio above 1: Datastar served more requests per second; p99 ratio below 1: Datastar's p99 "
              "was lower.", ""]
    rows = []
    for runtime, ds, rx in HEAD_TO_HEAD:
        for tier in TIERS:
            for cache in ("off", "on"):
                a, b = f"{tier}/{rx}-cache-{cache}", f"{tier}/{ds}-cache-{cache}"
                if a not in run.configs or b not in run.configs:
                    continue
                rows.append([runtime, tier, cache, f"{ds} / {rx}",
                             run.cell(b, ("rps", conns)), run.cell(a, ("rps", conns)), run.ratio(a, b, ("rps", conns))[0],
                             run.cell(b, ("p99_ms", conns), 1), run.cell(a, ("p99_ms", conns), 1),
                             run.ratio(a, b, ("p99_ms", conns))[0]])
    lines += table(["runtime", "tier", "cache", "Datastar / Remix", "Datastar rps", "Remix rps", "rps ratio",
                    "Datastar p99 ms", "Remix p99 ms", "p99 ratio"], rows)
    return lines


def report(root):
    run = Run(root)
    if not run.levels:
        sys.exit(f"report: no server results under {Path(root) / 'matrix'}")
    reps = Counter(len(run.reps(cid)) for cid in run.ids)
    lines = [f"# Timed run report: {Path(root).resolve().name}", "",
             f"{len(run.ids)} configurations; repetitions with data per configuration: "
             + ", ".join(f"{n} ({k}×)" for n, k in sorted(reps.items()))
             + (f" of {run.planned_reps} planned" if run.planned_reps else "") + ". Numbers and ratios only.", ""]
    for section in (at256, validity, headline, effects, browser, fullramp, caveats):
        lines += section(run)
    return "\n".join(lines)


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("root", help="the timed run's directory (with matrix/, optionally cwv/ and fullramp/)")
    p.add_argument("--out", help="where to write the report (default: <root>/report.md)")
    args = p.parse_args(argv)
    out = Path(args.out or Path(args.root) / "report.md")
    out.write_text(report(args.root))
    print(f"report: {out}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1:])
