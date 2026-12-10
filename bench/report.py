#!/usr/bin/env python3
"""Paired report of a timed run: the matched comparison first, then validity, per-configuration numbers
and paired ratios, the browser and full-ramp phases, caveats and a data key.

Reads <root>/matrix (bench/matrix.sh: <tier>/<variant>/r<rep>/server-c<conns>.json with oha-c*.json,
runs.jsonl, order.json, vcpu-probe/), and when present <root>/cwv (bench/cwv.sh) and
<root>/fullramp/<tier>/<variant>/r1 (bench/ramp.sh, one repetition), and writes <root>/report.md.
It states numbers and ratios, never rankings. Reader-facing tables name apps in plain words
(Datastar on Bun, Remix on Node.js) with vCPUs, workers and page cache in their own columns; the data
names (tuned, remix-bun, 1vcpu/...) appear only in the data key at the end.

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

# Display order: paired by runtime, Datastar before Remix; Go (no Remix counterpart) last.
STORES = ["tuned", "remix-bun", "tuned-node", "remix", "go"]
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
    return (TIERS.index(tier) if tier in TIERS else 9, meta["workers"], store, meta["cache"] == "on", variant)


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
                        self.excluded.setdefault(cid, []).append(f"repetition {rep}: {why}")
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

    def median_ratio(self, a, b, what):
        """The median of B/A over the pairs, or None (for the takeaway counts)."""
        vals = []
        for rep in sorted(set(self.reps(a)) & set(self.reps(b))):
            sa, sb = self.sample(a, rep, what), self.sample(b, rep, what)
            if isinstance(sa, tuple) and isinstance(sb, tuple) and sa[0]:
                vals.append(sb[0] / sa[0])
        return statistics.median(vals) if vals else None


# ---------- labels ----------

FRAMEWORK = {"tuned": "Datastar", "tuned-node": "Datastar", "go": "Datastar", "remix": "Remix", "remix-bun": "Remix"}
RUNTIME = {"tuned": "Bun", "remix-bun": "Bun", "tuned-node": "Node.js", "remix": "Node.js", "go": "Go"}
FLAG_LABEL = {"loadgen_saturated": "load generator saturated", "steal": "CPU steal > 2 %",
              "store_changed": "store changed during the level", "procs_changed": "process count changed",
              "oha_failed": "oha failed"}
CONFIG_HEAD = ["App", "vCPUs", "Workers", "Cache"]


def app(store):
    return f"{FRAMEWORK[store]} on {RUNTIME[store]}" if store in FRAMEWORK else store


def setup(cid):
    tier, variant = cid.split("/", 1)
    m = parse_variant(variant)
    return {"store": m["store"], "app": app(m["store"]), "vcpus": int(tier[0]) if tier[0].isdigit() else tier,
            "workers": m["workers"], "cache": m["cache"]}


def config_cells(cid):
    s = setup(cid)
    return [s["app"], s["vcpus"], s["workers"], s["cache"]]


def vcpus(n):
    return f"{n} vCPU" + ("s" if n != 1 else "")


def config_title(cid, cache=True):
    s = setup(cid)
    parts = [s["app"], vcpus(s["vcpus"])]
    if s["workers"] > 1:
        parts.append(f"{s['workers']} workers")
    if cache:
        parts.append(f"cache {s['cache']}")
    return " · ".join(parts)


def conns_label(c):
    return "idle" if c == 0 else f"{c:,}"


# ---------- sections ----------

def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    return out + ["| " + " | ".join(str(c) for c in row) + " |" for row in rows] + [""]


def pct(k, n):
    return f"{100 * k / n:.0f}%" if n else "—"


def has_fd(run):
    return any(r.get("fd_errors") for d in run.levels.values() for rep in d.values() for r in rep.values())


def at256(run, conns=256):
    """Fixed concurrency first: Datastar against Remix on the same runtime, page cache and vCPUs, then
    every app in every primary configuration, all at the same number of connections."""
    lines = [f"## 1. Datastar against Remix at {conns:,} connections", "",
             f"Same runtime, same page cache, same vCPUs, one app process, {conns:,} concurrent connections "
             "(oha, 15 s per repetition). Median over repetitions (min–max). Ratio = Datastar ÷ Remix, "
             "paired by repetition number: above 1, Datastar served more requests per second; for p99, below 1 "
             f"means Datastar's p99 was lower. {NOISY}n = repetitions (or pairs) with more than 2 % CPU steal, "
             f"kept; {CAPPED}n = capped, left out (section 2).", ""]
    matched = []
    for runtime, ds, rx in HEAD_TO_HEAD:
        for tier in TIERS:
            for cache in ("off", "on"):
                a, b = f"{tier}/{rx}-cache-{cache}", f"{tier}/{ds}-cache-{cache}"
                if a in run.configs and b in run.configs:
                    matched.append((runtime, tier, cache, a, b))
    for title, what, d, unit in ((f"Requests per second", ("rps", conns), 0, "req/s"),
                                 (f"p99 latency", ("p99_ms", conns), 1, "ms")):
        rows = [[runtime, setup(a)["vcpus"], cache, run.cell(b, what, d), run.cell(a, what, d),
                 run.ratio(a, b, what)[0]] for runtime, tier, cache, a, b in matched]
        lines += [f"### {title} ({unit})", ""] + table(
            ["Runtime", "vCPUs", "Cache", f"Datastar {unit}", f"Remix {unit}", "Datastar ÷ Remix"], rows)
    if matched:
        where = lambda what, keep: [f"{rt}, {vcpus(setup(a)['vcpus'])}, cache {c}"  # noqa: E731
                                    for rt, _, c, a, b in matched
                                    if (r := run.median_ratio(a, b, what)) is not None and keep(r)]
        more = where(("rps", conns), lambda r: r > 1)
        fewer = where(("rps", conns), lambda r: r < 1)
        lower = where(("p99_ms", conns), lambda r: r < 1)
        errors = [s[0] for _, _, _, a, b in matched for cid in (a, b) for rep in run.reps(cid)
                  if isinstance(s := run.sample(cid, rep, ("error_pct", conns)), tuple)]
        top = max(errors, default=0)
        lines += ["Takeaways, from the median ratios above:", "",
                  f"- Requests per second: Datastar served more in {len(more)} of {len(matched)} matched "
                  f"configurations ({'; '.join(more) or 'none'}), Remix in {len(fewer)} "
                  f"({'; '.join(fewer) or 'none'}).",
                  f"- p99 latency: Datastar's was lower in {len(lower)} of {len(matched)} "
                  f"({'; '.join(lower) or 'none'}).",
                  "- Errors: " + ("0.00 % in every repetition of these configurations." if top == 0 else
                                  f"at most {num(top, 2)} % in any repetition of these configurations."), ""]
    ids = [cid for cid in run.ids if run.configs[cid].get("kind") == "primary"]
    lines += [f"### Every app at {conns:,} connections", "",
              "One app process, every page-cache and vCPU setting, Datastar on Go included. Median over "
              "repetitions (min–max).", ""]
    errors = [s[0] for cid in ids for rep in run.reps(cid)
              if isinstance(s := run.sample(cid, rep, ("error_pct", conns)), tuple)]
    clean = bool(errors) and max(errors) == 0
    rows = [[setup(cid)["app"], setup(cid)["vcpus"], setup(cid)["cache"], run.cell(cid, ("rps", conns)),
             run.cell(cid, ("p99_ms", conns), 1)] + ([] if clean else [run.cell(cid, ("error_pct", conns), 2)])
            for cid in sorted(ids, key=lambda c: (STORES.index(setup(c)["store"]) if setup(c)["store"] in STORES else 9,
                                                  config_order(c)))]
    lines += table(["App", "vCPUs", "Cache", "Req/s", "p99 ms"] + ([] if clean else ["Errors %"]), rows)
    if clean:
        lines += [f"Errors: 0.00 % in every repetition of every app above at {conns:,} connections.", ""]
    return lines


def validity(run):
    lines = ["## 2. Run validity", "",
             "A level is one repetition of one configuration at one number of connections. "
             f"**Capped** ({CAPPED}): the load generator was saturated, oha failed or the store changed during "
             "the level; capped levels are left out of every number and counted where they would have been. "
             f"**Noisy** ({NOISY}): more than 2 % CPU steal on the app or load-generator vCPUs; kept and counted. "
             f"In the tables, {NOISY}n / {CAPPED}n after a cell = how many repetitions (or pairs) behind it were "
             "noisy / capped.", ""]
    # Repetitions and failed runs.
    ok = Counter(r["id"] for r in run.runs if r.get("status") == "ok")
    failed = [r for r in run.runs if r.get("status") != "ok"]
    planned = run.planned_reps
    lines += ["### Repetitions", "",
              f"{len(run.runs)} runs recorded, {len(failed)} failed; "
              f"{str(planned) + ' repetitions planned per configuration' if planned else 'no run plan (order.json)'}.", ""]
    left_out = any(run.excluded.values())
    rows = []
    for cid in run.ids:
        c = run.configs[cid]
        rows.append(config_cells(cid) + ["yes" if c.get("as_shipped") else "no", ok.get(cid, 0), len(run.reps(cid))]
                    + (["; ".join(run.excluded.get(cid, []))] if left_out else []))
    lines += table(CONFIG_HEAD + ["As shipped", "OK runs", "Used"] + (["Left out"] if left_out else []), rows)
    if failed:
        lines += ["Failed runs:", ""]
        lines += [f"- {config_title(r.get('id'))}, repetition {r.get('rep')}: status {r.get('status')}, "
                  f"exit {r.get('exit')}" for r in failed if r.get("id")]
        lines.append("")
    # Flag shares: only the flags that occur get a column.
    recs_of = {cid: [r for rep in run.levels.get(cid, {}).values() for r in rep.values()] for cid in run.ids}
    every = [r for recs in recs_of.values() for r in recs]
    seen = [f for f in FLAGS if f != "steal" and any(f in (r.get("flags") or []) for r in every)]
    fd = has_fd(run)
    absent = [FLAG_LABEL[f] for f in FLAGS if f != "steal" and f not in seen]
    lines += ["### Flags", "",
              "Share of levels (every repetition × number of connections) with each mark. Noisy = CPU steal "
              "> 2 %." + (f" No level had: {', '.join(absent)}." if absent else "")
              + ("" if fd else " oha never hit its own open-file limit (\"Too many open files\")."), ""]
    rows = []
    for cid in run.ids:
        recs = recs_of[cid]
        n = len(recs)
        has = lambda f: sum(f in (r.get("flags") or []) for r in recs)  # noqa: E731
        rows.append(config_cells(cid) + [n, pct(sum(r["noisy"] for r in recs), n), pct(sum(r["capped"] for r in recs), n)]
                    + [pct(has(f), n) for f in seen] + ([pct(sum(bool(r.get("fd_errors")) for r in recs), n)] if fd else []))
    lines += table(CONFIG_HEAD + ["Levels", "Noisy", "Capped"] + [FLAG_LABEL[f] for f in seen]
                   + (["oha open-file limit"] if fd else []), rows)
    # CPU load and steal.
    lines += ["### Load generator and CPU steal", "",
              "Load generator busy: the most, over all levels, of the load-generator vCPUs (4-7) in use. "
              "Steal: share of time the hypervisor took from the vCPUs, over all levels.", ""]
    rows = []
    for cid in run.ids:
        recs = recs_of[cid]
        steal = [r.get("app_steal_pct") for r in recs if r.get("app_steal_pct") is not None]
        rows.append(config_cells(cid) + [
            num(max((r.get("load_busy_pct") or 0) for r in recs), 1) if recs else "—",
            num(statistics.median(steal), 2) if steal else "—", num(max(steal), 2) if steal else "—",
            num(max((r.get("load_steal_pct") or 0) for r in recs), 2) if recs else "—"])
    lines += table(CONFIG_HEAD + ["Load gen. busy, max %", "App steal, median %", "App steal, max %",
                                  "Load gen. steal, max %"], rows)
    # Errors at the top levels.
    top = sorted({c for d in run.levels.values() for rep in d.values() for c in rep})[-2:]
    lines += ["### Errors at the highest loads", "",
              f"Errors (%) at {' and '.join(f'{c:,}' for c in top)} connections, median (min–max) over repetitions."
              + (" \"w/o fd\": without oha's own \"Too many open files\" errors; \"fd errors\": the most of those "
                 "in one level." if fd else ""), ""]
    rows, header = [], list(CONFIG_HEAD)
    for c in top:
        header += [f"Errors % @{c:,}"] + ([f"w/o fd @{c:,}", f"fd errors @{c:,}"] if fd else [])
    for cid in run.ids:
        row = config_cells(cid)
        for c in top:
            at = [r for r in (run.level(cid, rep, c) for rep in run.reps(cid)) if r]
            row.append(spread([r.get("error_pct") for r in at], 2))
            if fd:
                row += [spread([r.get("error_pct_no_fd") for r in at], 2),
                        max((r.get("fd_errors") or 0 for r in at), default="—")]
        rows.append(row)
    lines += table(header, rows)
    # Saturation of the app vCPUs.
    lines += ["### Were the app vCPUs busy?", "",
              "Busy share of each app vCPU (1.00 = busy the whole level; two vCPUs: first / second), median over "
              "repetitions, at each repetition's best level and at 256 and 1,024 connections (capped levels "
              "left out).", ""]
    rows = []
    for cid in run.ids:
        def busy(recs):
            recs = [r for r in recs if r and not r["capped"] and r.get("app_busy_per_vcpu")]
            if not recs:
                return "—"
            per = zip(*[r["app_busy_per_vcpu"] for r in recs])
            return " / ".join(num(statistics.median(v), 2) for v in per)
        reps = run.reps(cid)
        rows.append(config_cells(cid) + [busy([run.best(cid, rep)[1] for rep in reps]),
                                         busy([run.level(cid, rep, 256) for rep in reps]),
                                         busy([run.level(cid, rep, 1024) for rep in reps])])
    lines += table(CONFIG_HEAD + ["Best level", "@256", "@1,024"], rows)
    # vCPU probe.
    if run.probes:
        cpus = sorted({p.get("app_cpus", "") for p in run.probes.values()})
        lines += ["### vCPU probe", "",
                  f"bench/vcpu-probe.sh: capacity of the two app vCPUs ({', '.join(cpus)}) relative to one of them "
                  "(a CPU-bound loop; 2.00 = twice one vCPU), with the load-generator vCPUs idle and busy, "
                  "before and after each repetition.", ""]
        rows = []
        for name, p in run.probes.items():
            m = re.match(r"^r(\d+)-(before|after)$", name)
            rows.append([m[1] if m else name, m[2] if m else "", p.get("idle", {}).get("ratio", "—"),
                         p.get("load_busy", {}).get("ratio", "—")])
        rows.sort(key=lambda r: (int(r[0]) if str(r[0]).isdigit() else 0, r[1] != "before"))
        lines += table(["Repetition", "When", "Load gen. idle", "Load gen. busy"], rows)
    return lines


def peak_levels(run, cid):
    levels = Counter(run.best(cid, rep)[0] for rep in run.reps(cid))
    levels.pop(None, None)
    return ", ".join(f"{c:,} (×{n})" if n > 1 else f"{c:,}" for c, n in sorted(levels.items(), key=lambda cn: (-cn[1], cn[0]))) or "—"


def headline(run):
    lines = ["## 3. Per configuration", "",
             "Median over repetitions (min–max). Peak: each repetition's best level (most requests per second "
             "among its levels that are not capped); \"peak at\" counts how often each number of connections "
             "was the best. Memory is in section 4 (e).", "",
             "### Throughput (req/s)", ""]
    rows = [config_cells(cid) + [run.cell(cid, "peak"), peak_levels(run, cid), run.cell(cid, ("rps", 256)),
                                 run.cell(cid, ("rps", 1024))] for cid in run.ids]
    lines += table(CONFIG_HEAD + ["Peak", "Peak at (connections)", "@256", "@1,024"], rows)
    fd = has_fd(run)
    lines += ["### Latency and errors", "",
              "p99 latency in ms; errors in %." + (" \"w/o fd\": without oha's own \"Too many open files\" "
                                                  "errors (see Caveats)." if fd else ""), ""]
    rows = [config_cells(cid) + [run.cell(cid, ("p99_ms", 256), 1), run.cell(cid, ("p99_ms", 1024), 1)]
            + error_cells(run, cid, fd) for cid in run.ids]
    lines += table(CONFIG_HEAD + ["p99 ms @256", "p99 ms @1,024"] + error_header(fd), rows)
    return lines


def error_header(fd):
    return [h for c in ("1,024", "2,048") for h in ([f"Errors % @{c}"] + ([f"w/o fd @{c}"] if fd else []))]


def error_cells(run, cid, fd):
    fields = ("error_pct", "error_pct_no_fd") if fd else ("error_pct",)
    return [run.cell(cid, (field, c), 2) for c in (1024, 2048) for field in fields]


RPS_COLS = [("Peak", "peak"), ("@256", ("rps", 256)), ("@1,024", ("rps", 1024))]
P99_COLS = [("@256", ("p99_ms", 256)), ("@1,024", ("p99_ms", 1024))]


def pairs(run):
    """[(effect, a, b)] for every pair whose configurations exist; each effect is B ÷ A."""
    out = []
    have = set(run.ids)
    add = lambda effect, a, b: out.append((effect, a, b)) if a in have and b in have else None  # noqa: E731
    for tier in TIERS:  # Bun ÷ Node.js, same framework
        for node, bun in (("tuned-node", "tuned"), ("remix", "remix-bun")):
            for cache in ("off", "on"):
                add("runtime", f"{tier}/{node}-cache-{cache}", f"{tier}/{bun}-cache-{cache}")
    for tier in TIERS:
        for s in STORES:
            add("cache", f"{tier}/{s}-cache-off", f"{tier}/{s}-cache-on")
    for s in STORES:
        for cache in ("off", "on"):
            add("vcpus", f"1vcpu/{s}-cache-{cache}", f"2vcpu/{s}-cache-{cache}")
    for s in STORES:
        add("cluster", f"2vcpu/{s}-cache-{SHIPPED_CACHE[s]}", f"2vcpu/{s}-w2")
    return out


def ratio_tables(run, items, head, cells):
    """Two tables, requests per second and p99, of B ÷ A for each pair; head/cells label the rows."""
    if not items:
        return []
    n = [max(run.ratio(a, b, what)[1] for _, what in RPS_COLS + P99_COLS) for _, a, b in items]
    show_n = len(set(n)) > 1
    lines = [] if show_n else [f"{n[0]} repetition pairs behind each cell.", ""]
    for title, cols in (("Requests per second", RPS_COLS), ("p99 latency", P99_COLS)):
        rows = [cells(a, b) + ([k] if show_n else []) + [run.ratio(a, b, what)[0] for _, what in cols]
                for (_, a, b), k in zip(items, n)]
        lines += [f"{title}, ratio:", ""] + table(head + (["Pairs"] if show_n else []) + [h for h, _ in cols], rows)
    return lines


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
    lines = ["## 4. Paired effects", "",
             "Each cell: one configuration ÷ another, per repetition pair (same repetition number), median "
             "(min–max) over the pairs. Requests per second above 1: the first named served more; p99 above 1: "
             "its p99 latency was higher.", "",
             "### (a) Runtime: Bun ÷ Node.js, same framework, page cache and vCPUs", ""]
    lines += ratio_tables(run, by("runtime"), ["Framework", "vCPUs", "Cache"],
                          lambda a, b: [FRAMEWORK[setup(b)["store"]], setup(a)["vcpus"], setup(a)["cache"]])
    lines += ["### (b) Page cache: on ÷ off, same app and vCPUs", ""]
    lines += ratio_tables(run, by("cache"), ["App", "vCPUs"], lambda a, b: [setup(a)["app"], setup(a)["vcpus"]])
    lines += ["### (c) vCPUs: 2 ÷ 1, same app and page cache", ""]
    lines += ratio_tables(run, by("vcpus"), ["App", "Cache"], lambda a, b: [setup(a)["app"], setup(a)["cache"]])
    lines += ["Requests per second per busy core: requests per second ÷ busy app cores at each repetition's "
              "best level, median per vCPU count, then the paired ratio.", ""]
    rows = [[setup(a)["app"], setup(a)["cache"], run.cell(a, "peak_per_core"), run.cell(b, "peak_per_core"),
             run.ratio(a, b, "peak_per_core")[0]] for _, a, b in by("vcpus")]
    lines += table(["App", "Cache", "1 vCPU", "2 vCPUs", "2 ÷ 1"], rows)
    lines += ["### (d) Workers: two ÷ one process, 2 vCPUs, as shipped", "",
              "Each app with its own default page cache (Datastar on, Remix off).", ""]
    lines += ratio_tables(run, by("cluster"), ["App", "Cache"], lambda a, b: [setup(a)["app"], setup(a)["cache"]])
    rows, flagged = [], False
    for _, _, b in by("cluster"):
        for conns in (256, 1024):
            split = worker_split(run, b, conns)
            if not split:
                rows.append([setup(b)["app"], f"{conns:,}", "—", "—", "—", ""])
                continue
            n = max(len(w) for w, _, _ in split)
            workers = " / ".join(num(statistics.median(w[i] for w, _, _ in split if len(w) > i), 1) for i in range(n))
            low = min((min(w) for w, _, _ in split if w), default=None)
            flag = f"a worker at {num(low, 1)} %" if low is not None and low < 30 else ""
            flagged |= bool(flag)
            rows.append([setup(b)["app"], f"{conns:,}", workers, spread([p for _, p, _ in split], 1),
                         spread([h for _, _, h in split], 1), flag])
    lines += ["Worker CPU split: each process's share of the store's CPU time during the level, median over "
              "repetitions; workers larger first. "
              + ("Flag: a worker below 30 % in any repetition." if flagged else
                 "No worker fell below 30 % in any repetition."), ""]
    if not flagged:
        rows = [r[:-1] for r in rows]
    lines += table(["App", "Connections", "Workers %", "Primary %", "Helpers %"] + (["Flag"] if flagged else []), rows)
    lines += ["### (e) Memory", "",
              "Peak resident memory in MB: the largest over the levels of a repetition; median (min–max) over "
              "repetitions.", ""]
    by_app = sorted(run.ids, key=lambda c: (STORES.index(setup(c)["store"]) if setup(c)["store"] in STORES else 9,
                                            config_order(c)))
    lines += table(CONFIG_HEAD + ["Memory MB"], [config_cells(cid) + [run.cell(cid, "rss")] for cid in by_app])
    return lines


STATUS_LABEL = {"ok": "ok", "stopped (watchdog)": "stopped by watchdog", "stopped (manual)": "stopped by hand",
                "failed": "failed", "not_run": "not run"}


def browser(run):
    base = run.root / "cwv"
    if not base.is_dir():
        return []
    rows = sorted(cwv_summary.runs(base), key=lambda r: (config_order(f"{r['tier']}/{r['variant']}"), r["level"]))
    if not rows:
        return []
    lines = ["## 5. Browser (bench.ts, stores as shipped)", "",
             "The Remix team's bench.ts (Chrome) measured each store as shipped (Datastar with its page cache "
             "on, Remix without one) while oha held the given number of connections on the same store; idle = "
             "no load. bench.ts's two site columns both measure this one store; each value pools them. Desktop "
             "TTFB and LCP (cold cache): median over 5 routes × 2 columns; mobile LCP and TBT: median over 3 "
             "routes × 2 columns; INP: worst = max, median = median of the two columns' values, desktop / "
             "mobile; CLS: max over every route, column and device. All times in ms.", ""]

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
    by_config, first_failed = {}, {}
    for r in rows:
        cid = f"{r['tier']}/{r['variant']}"
        if (r["tier"], r["variant"], r["level"]) in stopped:
            status, detail = stopped[(r["tier"], r["variant"], r["level"])]
            r = dict(r, status=status, detail=detail)
        if r["status"] != "ok":
            detail = r["detail"] if r["status"] != "failed" else f"bench.ts reported: {r['detail']}"
            first_failed.setdefault(cid, (r["level"], r["status"], detail))
        v = r["values"]
        cls = [x for (s, _, m), pair in v.items() if m == "cls" for x in pair]
        by_config.setdefault(cid, {})[r["level"]] = {
            "Result": STATUS_LABEL.get(r["status"], r["status"]),
            "Desktop TTFB": med(v, "desktop_cold", "ttfb_ms", cwv_summary.ROUTES, 1),
            "Desktop LCP": med(v, "desktop_cold", "lcp_ms", cwv_summary.ROUTES),
            "Mobile LCP": med(v, "mobile", "lcp_ms", cwv_summary.MOBILE_ROUTES),
            "Mobile TBT": med(v, "mobile", "tbt_ms", cwv_summary.MOBILE_ROUTES),
            "INP worst, desktop / mobile": inp(v, "max_ms", max),
            "INP median, desktop / mobile": inp(v, "median_ms", statistics.median),
            "CLS max": f"{max(cls):g}" if cls else "—",
            "Flags": ", ".join(FLAG_LABEL.get(f, f) for f in r["flags"])}
    ids = sorted(by_config, key=config_order)
    levels = sorted({c for d in by_config.values() for c in d})
    any_flags = any(m["Flags"] for d in by_config.values() for m in d.values())
    lines += ["### Desktop LCP at a glance (ms)", "",
              "Median over the five routes; a level that did not complete shows how it ended.", ""]
    glance = lambda m: m["Desktop LCP"] if m["Result"] == "ok" else m["Result"]  # noqa: E731
    lines += table(["App", "vCPUs", "Workers"] + [conns_label(c) for c in levels],
                   [config_cells(cid)[:3] + [glance(by_config[cid][c]) if c in by_config[cid] else "—" for c in levels]
                    for cid in ids])
    metrics = [k for k in next(iter(by_config.values()))[levels[0]] if k != "Flags" or any_flags]
    for cid in ids:
        lines += [f"### {config_title(cid, cache=False)}", ""]
        lines += table(["Connections"] + [conns_label(c) for c in levels],
                       [[k] + [by_config[cid][c][k] if c in by_config[cid] else "—" for c in levels] for k in metrics])
    lines += ["### Levels that did not complete", "",
              "The first such level of each store; after it, as in the letter, its higher levels were not run.", ""]
    done = [cid for cid in ids if cid not in first_failed]
    for cid in ids:
        f = first_failed.get(cid)
        if f:
            lines.append(f"- {config_title(cid, cache=False)}, {conns_label(f[0])} connections: "
                         f"{STATUS_LABEL.get(f[1], f[1])} ({f[2]})")
    if done:
        lines.append(f"- Every level completed: {'; '.join(config_title(cid, cache=False) for cid in done)}.")
    return lines + [""]


def fullramp(run):
    data = load_levels(run.root / "fullramp")
    if not data:
        return []
    lines = ["## 6. Full ramp (one repetition)", "",
             "The letter's levels, once per configuration: requests per second, p99 latency and errors at each "
             f"number of connections. {NOISY} after the connections: noisy; {CAPPED}: capped (left as recorded "
             "here). One repetition shows the shape of each curve, not differences between apps.", ""]
    for cid in sorted(data, key=config_order):
        for rep, levels in sorted(data[cid].items()):
            mark = lambda r: (NOISY if r["noisy"] else "") + (CAPPED if r["capped"] else "")  # noqa: E731
            lines += [f"### {config_title(cid)}", ""]
            lines += table(["Connections", "Req/s", "p99 ms", "Errors %"],
                           [[f"{c:,}{mark(r)}", num(r["rps"]) if r.get("rps") is not None else "—",
                             num(r["p99_ms"], 1) if r.get("p99_ms") is not None else "—",
                             num(r["error_pct"], 2) if r.get("error_pct") is not None else "—"]
                            for c, r in sorted(levels.items())])
    return lines


def caveats(run):
    recs = [r for d in run.levels.values() for rep in d.values() for r in rep.values()]
    noisy = sum(r["noisy"] for r in recs)
    fd = [r for r in recs if r.get("fd_errors")]
    fd_levels = sorted({r["conns"] for r in fd})
    app_cpus = sorted({f"vCPU{'s' if ',' in r['app_cpus'] else ''} {r['app_cpus']} ({vcpus(int(r['tier'][0]))})"
                       for r in run.runs if r.get("app_cpus") and r.get("tier", "")[:1].isdigit()})
    lines = ["## 7. Caveats", "",
             "- **As shipped.** Each store's own default page cache: Datastar (on Bun, Node.js and Go) with the "
             "cache on, Remix (on Bun and Node.js) with it off; the two-worker runs and the browser phase use "
             "these defaults. Every other configuration in sections 1-4 sets the cache explicitly, on or off.",
             "- **What the caches serve.** The Datastar cache (Bun, Node.js) serves guests without a cart; "
             "Remix's cache serves only requests without a Cookie header; Go's as-shipped cache is a bounded LRU "
             "without TTL. oha sends no cookies, so with the cache on every measured request is eligible for a "
             "hit in every store; real traffic with sessions would hit less, differently per store.",
             f"- **Steal.** {noisy} of {len(recs)} levels ({pct(noisy, len(recs))}) had more than 2 % CPU steal on "
             "the app or load-generator vCPUs. They are kept and marked; section 2 gives the magnitudes.",
             ]
    if fd:
        opened = sorted({r["conns"] - r["fd_errors"] for r in fd})
        lines.append(f"- **Load-generator file-descriptor limit.** oha reported \"Too many open files\" at "
                     f"{len(fd)} levels (connections {', '.join(map(str, fd_levels))}), up to "
                     f"{max(r['fd_errors'] for r in fd):,} per level; connections minus these errors: "
                     f"{', '.join(map(str, opened))}, consistent with one error per connection oha could not open. "
                     "These levels then ran with fewer open connections than their label, and the error share "
                     "counts these client-side failures. "
                     "Sections 2-3 show errors with and without them (w/o fd). The validity rule does "
                     "not cap these levels.")
    lines += [
        f"- **vCPU layout.** The letter ran the store on vCPU 0 and oha on vCPU 1 of its VM. Here: the app on "
        f"{' or '.join(app_cpus) or '(not recorded)'}, oha on vCPUs 4-7, harness and browser on 1 and 3. "
        "The guest reports vCPUs 0-1, 2-3, 4-5 and 6-7 as sharing L1/L2. All allocations are vCPUs; nothing "
        "here says which physical cores or SMT threads they ran on.",
        "- **Pairing.** Repetitions are paired by number; both runs of a pair belong to the same pass over the "
        "configurations but not to the same minute.",
        "- **Open-file limit (observed here).** Every store and oha container ran with an open-file limit of "
        "65,536 (recorded per process in identity.json). A first attempt ran with Docker's default soft limit "
        "of 1,024: oha then failed with \"Too many open files\" above about 983 connections. Those runs were "
        "discarded and are not in this report; nor are the pilot runs or a full ramp cut off by the end of the run.",
        "- **Observed here vs. the letter's machine.** Everything above was measured on our VM. Whether the "
        "letter's runs hit the same 1,024 open-file default, or the same steal, cannot be told from its "
        "published files; any statement about that is inference, not measurement.",
        "- **Browser levels that did not complete.** Section 5 tells apart: \"stopped by watchdog\", a level "
        "that had not finished after 12 minutes and was ended; \"stopped by hand\", a level ended by hand "
        "before the watchdog existed (cwv/stopped-by-watchdog.tsv gives the minutes); \"failed\", bench.ts's "
        "own error, such as its 30 s page timeout; and \"not run\", the higher levels of a store after a "
        "level that did not complete, as in the letter.",
        ""]
    return lines


def data_key(run):
    stores = sorted({setup(cid)["store"] for cid in run.ids}, key=lambda s: STORES.index(s) if s in STORES else 9)
    lines = ["## Data key", "",
             "The names the result files use. Configuration directories: `<1vcpu|2vcpu>/<store>-cache-<on|off>` "
             "(one process, page cache set), `2vcpu/<store>-w2` (two workers, as shipped); each holds "
             "`r<repetition>/server-c<connections>.json` with oha's `oha-c<connections>.json` and "
             "`identity.json`. The browser phase uses `cwv/<1vcpu|2vcpu>/<store>[-w2]/`.", ""]
    lines += table(["App", "Store name in the data"], [[app(s), f"`{s}`"] for s in stores])
    return lines


HEAD_TO_HEAD = (("Bun", "tuned", "remix-bun"), ("Node.js", "tuned-node", "remix"))


def report(root):
    run = Run(root)
    if not run.levels:
        sys.exit(f"report: no server results under {Path(root) / 'matrix'}")
    reps = Counter(len(run.reps(cid)) for cid in run.ids)
    primary = sum(run.configs[c].get("kind") == "primary" for c in run.ids)
    lines = [f"# Benchmark report: {Path(root).resolve().name}", "",
             f"{len(run.ids)} server configurations ({primary} with the page cache set on or off, "
             f"{len(run.ids) - primary} two-worker runs as shipped); repetitions with data per configuration: "
             + ", ".join(f"{n} ({k}×)" for n, k in sorted(reps.items()))
             + (f" of {run.planned_reps} planned" if run.planned_reps else "") + ". Numbers and ratios only; "
             "the repository's README interprets them.", "",
             "Sections: 1. Datastar against Remix at 256 connections · 2. Run validity · 3. Per configuration · "
             "4. Paired effects · 5. Browser · 6. Full ramp · 7. Caveats · Data key. Requests per second are "
             "successful responses per second; latencies in ms; errors in % of requests.", ""]
    for section in (at256, validity, headline, effects, browser, fullramp, caveats, data_key):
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
