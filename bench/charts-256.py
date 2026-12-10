"""Bar charts of successful requests per second at 256 connections, one app process, from all five
repetitions of the timed run of 2026-12-09 (median per configuration). Writes
<outdir>/rps-256-cache-off.svg and rps-256-cache-on.svg: standalone SVGs in the letter's dark theme,
sized for a phone. With a timing root, first checks the numbers below against its matrix (read only).

    python3 bench/charts-256.py docs/charts results/timing-20261209
"""
import json
import statistics
import sys
from html import escape
from pathlib import Path

REPS = (1, 2, 3, 4, 5)
CONNS = 256
# (runtime, framework, store) -> rps at 256 connections: (1 vCPU off, on, 2 vCPUs off, on).
RPS = {
    ("Bun", "Datastar", "tuned"): (762, 9721, 762, 11182),
    ("Bun", "Remix", "remix-bun"): (497, 10635, 1000, 10690),
    ("Node.js", "Datastar", "tuned-node"): (274, 4354, 597, 4549),
    ("Node.js", "Remix", "remix"): (216, 4831, 456, 6098),
    ("Go", "Datastar", "go"): (857, 32434, 1736, 63484),
}
COLUMNS = [("1vcpu", "off"), ("1vcpu", "on"), ("2vcpu", "off"), ("2vcpu", "on")]
CPUS = {"1vcpu": "1 vCPU", "2vcpu": "2 vCPUs"}

# The letter's dark theme (open-letter/assets/core.css): panel surface, text, grid; Remix in its brand
# red as in bench/charts.py, Datastar in the theme's glow blue (red and blue stay apart under CVD).
BG, TEXT, STRONG, DIM, GRID = "#06142a", "#c9ddf2", "#f2f8ff", "#7d97b8", "rgb(47 140 255 / 30%)"
COLOR = {"Datastar": "#5cc8ff", "Remix": "#ff3c32"}
FONT = "'Exo 2', system-ui, -apple-system, 'Segoe UI', sans-serif"

W, PAD, X0 = 420, 16, 92  # bars start at X0; the value label sits after the bar end
X1 = W - PAD - 52
BAR, GAP, HEAD, SPACE = 18, 4, 22, 10


def verify(root):
    """Median of REPS at CONNS for each configuration, from bench/matrix.sh's tree; exits on a mismatch."""
    mdir = Path(root) / "matrix"
    status = {(r["id"], r["rep"]): r["status"] for r in map(json.loads, (mdir / "runs.jsonl").read_text().splitlines())}
    bad = []
    for (_, _, store), want in RPS.items():
        for (tier, cache), expected in zip(COLUMNS, want):
            cid = f"{tier}/{store}-cache-{cache}"
            recs = []
            for rep in REPS:
                assert status.get((cid, rep)) == "ok", f"{cid} r{rep}: {status.get((cid, rep))}"
                recs.append(json.loads((mdir / cid / f"r{rep}" / f"server-c{CONNS}.json").read_text()))
            assert all(r["workers"] == 1 and r["conns"] == CONNS and r["error_pct"] == 0 for r in recs), cid
            got = round(statistics.median(r["rps"] for r in recs))
            if got != expected:
                bad.append(f"{cid}: {got} in the run, {expected} here")
    if bad:
        sys.exit("\n".join(bad))
    print(f"verified {len(RPS) * len(COLUMNS)} medians against {mdir}")


def groups(cache, runtimes):
    """[(header, [(framework, value)])] in the order runtime, then CPUs, Datastar before Remix."""
    out = []
    for runtime in runtimes:
        for tier in ("1vcpu", "2vcpu"):
            col = COLUMNS.index((tier, cache))
            bars = [(fw, v[col]) for (rt, fw, _), v in RPS.items() if rt == runtime]
            out.append((f"{runtime} · {CPUS[tier]}", bars))
    return out


def text(x, y, s, size=13, fill=TEXT, anchor="start", weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{w}>{escape(s)}</text>'


def panel(y, gs, top, step, heading=None, marker=None):
    """One plot: group headers, labelled bars, grid and axis from 0 to top. Returns (svg parts, y after)."""
    g = []
    if heading:
        g.append(text(PAD, y + 14, heading[0], 14, STRONG, weight="600"))
        g.append(text(PAD, y + 31, heading[1], 12, DIM))
        y += 42
    x = lambda v: X0 + (X1 - X0) * v / top
    y0 = y
    rows = []
    for header, bars in gs:
        rows.append(text(PAD, y + 15, header, 13, STRONG, weight="600"))
        y += HEAD
        # Grid and axis behind each group's bars only, so the header above stays clear.
        for t in range(0, top + 1, step):
            g.append(f'<line x1="{x(t):.1f}" x2="{x(t):.1f}" y1="{y - 3:.1f}" y2="{y + len(bars) * (BAR + GAP) - GAP + 3:.1f}" stroke="{DIM if t == 0 else GRID}" stroke-width="1"/>')
        for fw, v in bars:
            rows.append(text(X0 - 8, y + 13.5, fw, 13, TEXT, "end"))
            rows.append(f'<rect x="{X0}" y="{y:.1f}" width="{x(v) - X0:.1f}" height="{BAR}" fill="{COLOR[fw]}"><title>{escape(header)}, {fw}: {v:,} req/s</title></rect>')
            rows.append(text(x(v) + 5, y + 13.5, f"{v:,}", 13, STRONG, weight="600"))
            y += BAR + GAP
        y += SPACE
    for t in range(0, top + 1, step):  # tick labels below the last group
        g.append(text(x(t), y + 6, f"{t:,}", 11, DIM, "middle"))
    if marker:  # where the other panel's scale ends, so the two scales can be compared
        v, label = marker
        g.append(f'<line x1="{x(v):.1f}" x2="{x(v):.1f}" y1="{y0 + HEAD - 3:.1f}" y2="{y - SPACE:.1f}" stroke="{STRONG}" stroke-width="1.5" stroke-dasharray="4 3"/>')
        g.append(text(x(v) + 5, y0 + 15, label, 11, DIM))
    return g + rows, y + 14


def alt(cache, gs):
    parts = []
    for header, bars in gs:
        parts.append(f"{header.replace(' · ', ', ')}: " + ", ".join(f"{fw} {v:,}" for fw, v in bars))
    return (f"Bar chart: successful requests per second at 256 connections, one app process, "
            f"rendered-page cache {cache}; higher is better. " + "; ".join(parts) + ". Remix has no Go version.")


CAPTION = [
    "Median of all 5 repetitions of the 2026-12-09 timed run;",
    "oha, 256 connections, 15 s per level after a warmup;",
    "successful (2xx) responses per second, 0 % errors. One app",
    "process pinned to 1 or 2 vCPUs of an 8-vCPU AMD EPYC 9554P",
    "VM. Some repetitions saw >2 % CPU steal and are kept. Remix",
    "has no Go version.",
]


def chart(name, cache, panels):
    """panels: [(groups, top, step, heading, marker)]."""
    body, y = [], 64
    all_groups = []
    for gs, top, step, heading, marker in panels:
        part, y = panel(y, gs, top, step, heading, marker)
        body += part
        all_groups += gs
        y += 8
    body.append(text(X0, y - 2, "successful requests per second →", 11, DIM))
    y += 18
    body.append(f'<line x1="{PAD}" x2="{W - PAD}" y1="{y:.1f}" y2="{y:.1f}" stroke="{GRID}"/>')
    for i, line in enumerate(CAPTION):
        body.append(text(PAD, y + 18 + 15 * i, line, 11, DIM))
    h = y + 18 + 15 * len(CAPTION)
    desc = alt(cache, all_groups)
    title = f"Requests per second at 256 connections, page cache {cache}"
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h:.0f}" width="{W}" height="{h:.0f}" role="img" aria-labelledby="{name}-t {name}-d" font-family="{FONT}">',
           f'<title id="{name}-t">{escape(title)}</title>',
           f'<desc id="{name}-d">{escape(desc)} {escape(" ".join(CAPTION))}</desc>',
           f'<rect width="{W}" height="{h:.0f}" fill="{BG}"/>',
           text(PAD, 26, "Requests/s at 256 connections", 17, STRONG, weight="700"),
           text(PAD, 46, f"Rendered-page cache {cache.upper()} · one app process · higher is better", 12, DIM),
           *body, "</svg>"]
    (OUT / f"{name}.svg").write_text("\n".join(svg) + "\n")
    print(f"{OUT / name}.svg\n  alt: {desc}")


OUT = Path(sys.argv[1])
if len(sys.argv) > 2:
    verify(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
chart("rps-256-cache-off", "off", [(groups("off", ["Bun", "Node.js", "Go"]), 2000, 500, None, None)])
chart("rps-256-cache-on", "on", [
    (groups("on", ["Bun", "Node.js"]), 12000, 3000, ("Bun and Node.js", "Scale 0–12,000"), None),
    (groups("on", ["Go"]), 80000, 20000, ("Go (Datastar only)", "Own scale 0–80,000, about 7× wider than above"), (12000, "12,000: end of the scale above")),
])
